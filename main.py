import tkinter as tk
from tkinter import messagebox, ttk
import ctypes
import os
import sys

sys.path.append(os.path.join(os.path.dirname(__file__), 'list_py'))
from circular_list_py import CircularList

class CppWrapper:
    def __init__(self, lib, ptr):
        self.lib = lib
        self.ptr = ptr
    def add_first(self, v): self.lib.add_first(self.ptr, v)
    def add_last(self, v): self.lib.add_last(self.ptr, v)
    def delete_value(self, v): self.lib.delete_value(self.ptr, v)
    def clear(self): self.lib.clear_list(self.ptr)
    def get_elements(self):
        size = ctypes.c_int()
        arr = self.lib.get_elements(self.ptr, ctypes.byref(size))
        if not arr: return []
        res = [arr[i] for i in range(size.value)]
        self.lib.free_elements(arr)
        return res
    def is_empty(self): return bool(self.lib.is_empty(self.ptr))

class App:
    def __init__(self, root):
        self.root = root
        self.root.title("Циклический двусвязный список")
        self.root.geometry("850x550")
        self.root.resizable(False, False)

        self.current_impl = None
        self.list_impl = None

        self.impl_var = tk.StringVar(value="Python")

        self.cpp_lib = None
        self.cpp_list_ptr = None

        self.create_widgets()
        self.change_implementation()

    def create_widgets(self):
        top_frame = ttk.LabelFrame(self.root, text="Выбор реализации", padding=10)
        top_frame.pack(fill="x", padx=10, pady=5)
        ttk.Radiobutton(top_frame, text="Python", variable=self.impl_var, value="Python", command=self.change_implementation).pack(side="left", padx=5)
        ttk.Radiobutton(top_frame, text="C++", variable=self.impl_var, value="C++", command=self.change_implementation).pack(side="left", padx=5)

        op_frame = ttk.LabelFrame(self.root, text="Операции", padding=10)
        op_frame.pack(fill="x", padx=10, pady=5)

        ttk.Label(op_frame, text="Значение:").grid(row=0, column=0, padx=5, pady=5, sticky="w")
        self.entry = ttk.Entry(op_frame, width=10)
        self.entry.grid(row=0, column=1, padx=5, pady=5)

        ttk.Button(op_frame, text="Добавить в начало", command=self.add_first).grid(row=0, column=2, padx=5, pady=5)
        ttk.Button(op_frame, text="Добавить в конец", command=self.add_last).grid(row=0, column=3, padx=5, pady=5)
        ttk.Button(op_frame, text="Удалить элемент", command=self.delete_val).grid(row=0, column=4, padx=5, pady=5)
        ttk.Button(op_frame, text="Очистить список", command=self.clear_list).grid(row=0, column=5, padx=5, pady=5)
        ttk.Button(op_frame, text="Выход", command=self.root.quit).grid(row=0, column=6, padx=5, pady=5)

        self.status = ttk.Label(self.root, text="Готов", relief="sunken")
        self.status.pack(fill="x", padx=10, pady=5)

        viz_frame = ttk.LabelFrame(self.root, text="Содержимое списка (порядок: с головы по кругу)", padding=10)
        viz_frame.pack(fill="both", expand=True, padx=10, pady=5)
        self.listbox = tk.Listbox(viz_frame, height=15)
        self.listbox.pack(fill="both", expand=True)

    def load_cpp_lib(self):
        ext = ".dll" if os.name == "nt" else ".so"
        lib_path = os.path.join(os.path.dirname(__file__), "list_cpp", "libcircular_list" + ext)
        if not os.path.exists(lib_path):
            messagebox.showerror("Ошибка", f"Файл библиотеки не найден: {lib_path}")
            return None
        try:
            lib = ctypes.CDLL(lib_path)
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось загрузить библиотеку: {e}")
            return None
        lib.create_list.argtypes = []
        lib.create_list.restype = ctypes.c_void_p
        lib.destroy_list.argtypes = [ctypes.c_void_p]
        lib.add_first.argtypes = [ctypes.c_void_p, ctypes.c_int]
        lib.add_last.argtypes = [ctypes.c_void_p, ctypes.c_int]
        lib.delete_value.argtypes = [ctypes.c_void_p, ctypes.c_int]
        lib.clear_list.argtypes = [ctypes.c_void_p]
        lib.get_size.argtypes = [ctypes.c_void_p]
        lib.get_size.restype = ctypes.c_int
        lib.is_empty.argtypes = [ctypes.c_void_p]
        lib.is_empty.restype = ctypes.c_int
        lib.get_elements.argtypes = [ctypes.c_void_p, ctypes.POINTER(ctypes.c_int)]
        lib.get_elements.restype = ctypes.POINTER(ctypes.c_int)
        lib.free_elements.argtypes = [ctypes.POINTER(ctypes.c_int)]
        return lib

    def change_implementation(self):
        if self.current_impl == "C++" and self.cpp_lib and self.cpp_list_ptr:
            self.cpp_lib.destroy_list(self.cpp_list_ptr)
            self.cpp_list_ptr = None
            self.cpp_lib = None

        impl = self.impl_var.get()
        self.current_impl = impl

        if impl == "Python":
            self.list_impl = CircularList()
        else:
            self.cpp_lib = self.load_cpp_lib()
            if self.cpp_lib is None:
                messagebox.showerror("Ошибка", "Не удалось загрузить C++ библиотеку, переключаюсь на Python")
                self.impl_var.set("Python")
                self.change_implementation()
                return
            self.cpp_list_ptr = self.cpp_lib.create_list()
            if not self.cpp_list_ptr:
                messagebox.showerror("Ошибка", "Не удалось создать C++ список")
                self.impl_var.set("Python")
                self.change_implementation()
                return
            self.list_impl = CppWrapper(self.cpp_lib, self.cpp_list_ptr)

        self.update_display()
        self.status.config(text=f"Реализация: {impl}")

    def update_display(self):
        if not self.list_impl:
            return
        try:
            elems = self.list_impl.get_elements()
            self.listbox.delete(0, tk.END)
            for val in elems:
                self.listbox.insert(tk.END, str(val))
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))

    def get_value(self):
        val_str = self.entry.get().strip()
        if not val_str:
            messagebox.showwarning("Предупреждение", "Введите значение")
            return None
        try:
            return int(val_str)
        except ValueError:
            messagebox.showerror("Ошибка", "Введите целое число")
            return None

    def add_first(self):
        v = self.get_value()
        if v is None: return
        try:
            self.list_impl.add_first(v)
            self.entry.delete(0, tk.END)
            self.update_display()
            self.status.config(text=f"Добавлено в начало: {v}")
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))

    def add_last(self):
        v = self.get_value()
        if v is None: return
        try:
            self.list_impl.add_last(v)
            self.entry.delete(0, tk.END)
            self.update_display()
            self.status.config(text=f"Добавлено в конец: {v}")
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))

    def delete_val(self):
        v = self.get_value()
        if v is None: return
        try:
            self.list_impl.delete_value(v)
            self.entry.delete(0, tk.END)
            self.update_display()
            self.status.config(text=f"Удалено: {v}")
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))

    def clear_list(self):
        try:
            self.list_impl.clear()
            self.update_display()
            self.status.config(text="Список очищен")
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))

if __name__ == "__main__":
    root = tk.Tk()
    app = App(root)
    root.mainloop()
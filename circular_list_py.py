class Node:
    def __init__(self, data):
        self.data = data
        self.next = None
        self.prev = None

class CircularList:
    def __init__(self):
        self.head = None
        self.size = 0

    def add_first(self, value):
        new_node = Node(value)
        if self.head is None:
            new_node.next = new_node
            new_node.prev = new_node
            self.head = new_node
        else:
            last = self.head.prev
            new_node.next = self.head
            new_node.prev = last
            last.next = new_node
            self.head.prev = new_node
            self.head = new_node
        self.size += 1

    def add_last(self, value):
        new_node = Node(value)
        if self.head is None:
            new_node.next = new_node
            new_node.prev = new_node
            self.head = new_node
        else:
            last = self.head.prev
            new_node.next = self.head
            new_node.prev = last
            last.next = new_node
            self.head.prev = new_node
            # head не меняется
        self.size += 1

    def delete_value(self, value):
        if self.head is None:
            raise Exception("Список пуст")
        cur = self.head
        while True:
            if cur.data == value:
                # Удаляем cur
                if cur.next == cur:  # единственный элемент
                    self.head = None
                else:
                    cur.prev.next = cur.next
                    cur.next.prev = cur.prev
                    if cur == self.head:
                        self.head = cur.next
                self.size -= 1
                return
            cur = cur.next
            if cur == self.head:
                break
        raise Exception("Элемент не найден")

    def clear(self):
        self.head = None
        self.size = 0

    def get_elements(self):
        if self.head is None:
            return []
        elements = []
        cur = self.head
        while True:
            elements.append(cur.data)
            cur = cur.next
            if cur == self.head:
                break
        return elements

    def get_size(self):
        return self.size

    def is_empty(self):
        return self.head is None
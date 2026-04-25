#include "circular_list.h"
#include <cstdlib>
#include <stdexcept>

struct Node {
    int data;
    Node* next;
    Node* prev;
};

struct List {
    Node* head;
    int size;
    List() : head(nullptr), size(0) {}
    ~List() { clear(); }
    void clear() {
        while (head != nullptr) {
            if (head->next == head) {
                delete head;
                head = nullptr;
            } else {
                Node* to_delete = head;
                head->prev->next = head->next;
                head->next->prev = head->prev;
                head = head->next;
                delete to_delete;
            }
        }
        size = 0;
    }
};

void* create_list() {
    return new List();
}

void destroy_list(void* list) {
    delete static_cast<List*>(list);
}

void add_first(void* list, int value) {
    List* l = static_cast<List*>(list);
    Node* newNode = new Node{value, nullptr, nullptr};
    if (l->head == nullptr) {
        newNode->next = newNode;
        newNode->prev = newNode;
        l->head = newNode;
    } else {
        Node* last = l->head->prev;
        newNode->next = l->head;
        newNode->prev = last;
        last->next = newNode;
        l->head->prev = newNode;
        l->head = newNode;
    }
    l->size++;
}

void add_last(void* list, int value) {
    List* l = static_cast<List*>(list);
    Node* newNode = new Node{value, nullptr, nullptr};
    if (l->head == nullptr) {
        newNode->next = newNode;
        newNode->prev = newNode;
        l->head = newNode;
    } else {
        Node* last = l->head->prev;
        newNode->next = l->head;
        newNode->prev = last;
        last->next = newNode;
        l->head->prev = newNode;
        // head не меняется
    }
    l->size++;
}

void delete_value(void* list, int value) {
    List* l = static_cast<List*>(list);
    if (l->head == nullptr) return;
    Node* cur = l->head;
    do {
        if (cur->data == value) {
            if (cur->next == cur) {
                delete cur;
                l->head = nullptr;
            } else {
                cur->prev->next = cur->next;
                cur->next->prev = cur->prev;
                if (cur == l->head) l->head = cur->next;
                delete cur;
            }
            l->size--;
            return;
        }
        cur = cur->next;
    } while (cur != l->head);
    // элемент не найден – ничего не делаем (ошибка обрабатывается в GUI)
}

void clear_list(void* list) {
    static_cast<List*>(list)->clear();
}

int get_size(void* list) {
    return static_cast<List*>(list)->size;
}

int is_empty(void* list) {
    return static_cast<List*>(list)->head == nullptr ? 1 : 0;
}

int* get_elements(void* list, int* size) {
    List* l = static_cast<List*>(list);
    *size = l->size;
    if (l->size == 0) return nullptr;
    int* arr = (int*)malloc(l->size * sizeof(int));
    if (!arr) return nullptr;
    Node* cur = l->head;
    int idx = 0;
    do {
        arr[idx++] = cur->data;
        cur = cur->next;
    } while (cur != l->head);
    return arr;
}

void free_elements(int* arr) {
    free(arr);
}
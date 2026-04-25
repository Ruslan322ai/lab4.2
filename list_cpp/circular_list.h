#ifndef CIRCULAR_LIST_H
#define CIRCULAR_LIST_H

#ifdef __cplusplus
extern "C" {
#endif

void* create_list();
void destroy_list(void* list);
void add_first(void* list, int value);
void add_last(void* list, int value);
void delete_value(void* list, int value);
void clear_list(void* list);
int get_size(void* list);
int is_empty(void* list);
int* get_elements(void* list, int* size);
void free_elements(int* arr);

#ifdef __cplusplus
}
#endif

#endif
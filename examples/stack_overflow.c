#include <stdio.h>
#include <string.h>

int main(void) {
    char name[8];

    strcpy(name, "this input is too long");
    printf("hello %s\n", name);
    return 0;
}

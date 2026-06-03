#include <stdio.h>
#include <stdlib.h>
#include <string.h>

int main(void) {
    char *message = malloc(16);
    strcpy(message, "ECE 202");

    free(message);
    printf("message: %s\n", message);
    return 0;
}

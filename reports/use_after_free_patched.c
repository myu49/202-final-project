#include <stdio.h>
#include <stdlib.h>
#include <string.h>

int main(void) {
    char *message = malloc(16);
    if (message == NULL) {
        fprintf(stderr, "allocation failed\n");
        return 1;
    }
    snprintf(message, 16, "%s", "ECE 202");

    printf("message: %s\n", message);
    free(message);
    message = NULL;
    return 0;
}

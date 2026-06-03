#include <stdio.h>

int main(void) {
    int scores[3] = {90, 91, 92};

    scores[3] = 100;
    printf("last score: %d\n", scores[2]);
    return 0;
}

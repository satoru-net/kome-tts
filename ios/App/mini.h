#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
typedef struct Mini Mini;
Mini *mini_open(const char *voice, const char *accent);
void mini_free(char *s);
char *mini_sentences(const char *text);
char *mini_prepare(const Mini *m, const char *text);
char *mini_reading(const Mini *m, const char *moras, const uint16_t *f, size_t n);
bool mini_say(const Mini *m, const char *text, const char *moras, const uint16_t *f, size_t n, float speed, uint64_t seed, void (*to)(void *who, const float *pcm, size_t count), void *who);

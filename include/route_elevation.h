#pragma once
#include <stdint.h>
#ifdef _WIN32
# ifdef RE_BUILD
#  define RE_API __declspec(dllexport)
# else
#  define RE_API __declspec(dllimport)
# endif
#else
# define RE_API __attribute__((visibility("default")))
#endif
#ifdef __cplusplus
extern "C" {
#endif

typedef double (*re_sample_fn)(int32_t x, int32_t y, void *context);
RE_API uint32_t re_abi(void);
RE_API void *re_load(const uint8_t *weights, uint32_t bytes);
RE_API void re_release(void *model);
// Return number of heights or a negative status. stats must have 6 doubles.
// [horizontal, ascent, descent, distance3d, branch (0=prior,1=network), count]
// Insufficient capacity (-4) sets stats but leaves heights untouched.
RE_API int32_t re_run(const void *model, const double *lon_lat, uint32_t points,
                      re_sample_fn sample, void *context, double *stats,
                      double *heights, uint32_t capacity);
#ifdef __cplusplus
}
#endif

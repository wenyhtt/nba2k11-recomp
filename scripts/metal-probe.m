// Standalone device check for the Xenalloy investigation. No game or SDK needed.
#import <Foundation/Foundation.h>
#import <Metal/Metal.h>
#include <stdio.h>

int main(void) {
  @autoreleasepool {
    id<MTLDevice> gpu = MTLCreateSystemDefaultDevice();
    if (!gpu) {
      fprintf(stderr, "No default Metal device\n");
      return 1;
    }
    printf("%s: Mac2=%d Apple4=%d Apple7=%d unified=%d ROG=%d BC=%d MSAA2=%d MSAA4=%d\n",
           gpu.name.UTF8String, [gpu supportsFamily:MTLGPUFamilyMac2],
           [gpu supportsFamily:MTLGPUFamilyApple4], [gpu supportsFamily:MTLGPUFamilyApple7],
           gpu.hasUnifiedMemory, gpu.areRasterOrderGroupsSupported, gpu.supportsBCTextureCompression,
           [gpu supportsTextureSampleCount:2], [gpu supportsTextureSampleCount:4]);
    printf("Max buffer: %lu MiB; recommended working set: %llu MiB\n",
           (unsigned long)(gpu.maxBufferLength >> 20),
           (unsigned long long)(gpu.recommendedMaxWorkingSetSize >> 20));
    const NSUInteger bytes = 512UL << 20;
    id<MTLBuffer> buffer = [gpu newBufferWithLength:bytes
        options:MTLResourceStorageModeShared | MTLResourceHazardTrackingModeUntracked];
    if (!buffer) {
      fprintf(stderr, "512 MiB shared allocation failed\n");
      return 1;
    }
    NSError *error = nil;
    NSString *source = @"#include <metal_stdlib>\n"
                        "kernel void probe(device uint* p [[buffer(0)]]) { p[134217727] = p[0] + 1; }";
    id<MTLLibrary> library = [gpu newLibraryWithSource:source options:nil error:&error];
    id<MTLComputePipelineState> pipeline = library ?
        [gpu newComputePipelineStateWithFunction:[library newFunctionWithName:@"probe"]
                                          error:&error] : nil;
    if (!pipeline) {
      fprintf(stderr, "Shader compilation failed: %s\n", error.localizedDescription.UTF8String);
      return 1;
    }
    uint32_t *words = buffer.contents;
    words[0] = 41;
    words[bytes / sizeof(*words) - 1] = 0;
    id<MTLCommandQueue> queue = [gpu newCommandQueue];
    id<MTLCommandBuffer> command = [queue commandBuffer];
    id<MTLComputeCommandEncoder> encoder = [command computeCommandEncoder];
    [encoder setComputePipelineState:pipeline];
    [encoder setBuffer:buffer offset:0 atIndex:0];
    [encoder dispatchThreadgroups:MTLSizeMake(1, 1, 1) threadsPerThreadgroup:MTLSizeMake(1, 1, 1)];
    [encoder endEncoding];
    [command commit];
    [command waitUntilCompleted];
    if (command.status != MTLCommandBufferStatusCompleted ||
        words[bytes / sizeof(*words) - 1] != 42) {
      fprintf(stderr, "Shared buffer GPU round trip failed\n");
      return 1;
    }
    puts("512 MiB shared buffer GPU round trip passed");
    return 0;
  }
}

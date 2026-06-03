# Methodology

This document explains the methodology used in the local MLPerf-style inference lab.

## Scope

This is an internal engineering benchmark for the user's LAN-based AI infrastructure. It is not an official MLPerf submission. The goal is to adopt the practical discipline of MLPerf-style testing: fixed models, fixed shapes, warmup, repeated measurements, latency percentiles, throughput, and reproducible artifacts.

## Nodes

| Node                  |         Roll                                                       | Current status                                                            |
|-----------------------|--------------------------------------------------------------------|---------------------------------------------------------------------------|
| Node1 RTX workstation | AI orchestration, model inference, stream receiver                 | CPU benchmark and camera-stream benchmark complete                        |
| Node2 Jetson          | C922 camera source, future TensorRT target                         | Camera sender validated; tegrastats log captured; TensorRT result pending |
| Node3 i.MX93          | Future NPU/CPU fallback node                                       | Deferred                                                                  |

## Scenarios

### SingleStream-style synthetic inference

The runner creates one random input tensor with the model's expected shape and invokes ONNX Runtime repeatedly. This isolates model runtime latency without camera, decode, or preprocessing overhead.

### Camera-stream end-to-end inference

The camera-stream runner receives RTP/JPEG frames from Node2, decodes them through GStreamer/OpenCV, preprocesses them to YOLO input shape, and runs ONNX Runtime inference.

### Visual preview

The preview runner validates the stream visually but should not be used for formal latency measurements because `cv2.imshow()` can alter timing.

## Metrics collected

For model-only inference: count, mean, p50, p90, p95, p99, min, max, and throughput qps.

For camera stream: stream + preprocess + inference total latency, preprocess latency, inference latency, and end-to-end throughput.

## Current results summary

| Scenario                       | Mean     | P50      | P95      | P99      | Throughput |
|--------------------------------|---------:|---------:|---------:|---------:|-----------:|
| Node1 YOLOv8n CPU SingleStream | 10.41 ms | 10.39 ms | 10.52 ms | 10.66 ms | 96.02 qps |
| Camera stream Run 1 total      | 66.40 ms | 67.79 ms | 68.44 ms | 68.96 ms | 15.06 FPS |
| Camera stream Run 2 total      | 66.38 ms | 67.76 ms | 68.37 ms | 68.71 ms | 15.07 FPS |

## Current interpretation

Node1 CPU inference is not the bottleneck. The current end-to-end camera stream runs at about 15 FPS, while YOLOv8n CPU inference takes about 11.2 ms. 
The benchmark demonstrates that the existing product prototype can run a single-camera YOLOv8n loop on Node1 CPU while reserving RTX acceleration for 
larger models or future multi-stream scenarios.

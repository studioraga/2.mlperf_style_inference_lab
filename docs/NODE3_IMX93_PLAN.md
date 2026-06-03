# Node3 i.MX93 Future Plan

Node3 is planned as an NPU/CPU fallback node but was intentionally deferred.

## Bring-up goals

1. Connect Node3 to the same LAN.
2. Establish SSH, time sync, and basic package/runtime setup.
3. Run CPU fallback first with a small model.
4. Add i.MX93 NPU delegate path after base CPU validation.
5. Compare against Node1 CPU and Node2 Jetson.

## Candidate model strategy

Start with smaller models than YOLOv8n if NPU support requires quantized or TFLite-compatible models: MobileNetV2 classification, tiny object detector, quantized int8 image classifier, and later an NPU-compatible detection model.

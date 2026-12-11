# Integration guide

Begin with [EPU compatibility](epu-compatibility.md) and the contracts under `specs/interfaces/`. Host-independent core exposes configuration, capability and data endpoint interfaces. Board/SoC-specific adapter owns bus translation and system policies. Require a tested reset sequence, clock crossing, timeout and recovery before marking a host supported. A standalone third-party SoC can use eFPGA without EPU, EoS or eAI.

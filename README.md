# SIBERIAN FISHING

A realistic winter ice-fishing simulator for Windows.

## Project direction
- Engine: Unreal Engine 5 (C++ project scaffold; target UE 5.4 initially).
- Platforms: Windows 10/11.
- Modes: single-player and online co-op/multiplayer.
- Performance target: scalable settings, including a low-end profile for Radeon RX 470-class GPUs and 8 GB RAM.
- Language: Russian-first UI.

## Planned systems
1. First-person player controller and a compact, polished winter lake vertical slice.
2. Ice fishing: auger holes, rods, tackle, bait, bite detection and fish fighting.
3. Fish species, size/weight simulation, catch journal and records.
4. Shops for tackle, lures, bait, clothing and equipment; fish sale and progression economy.
5. Local save system for progression, inventory, settings and player state.
6. Graphics menu with individual quality controls, resolution, display mode, frame cap, VSync, FOV, brightness and saved preferences.
7. Online friends, invites, private sessions and shared fishing. Online persistence and anti-cheat will be designed separately from local saves.
8. Weather, snow, wind, time of day, cold exposure, tent and campfire systems.

## Build status
This repository currently contains the initial Unreal project scaffold and design notes. It is **not yet a playable build**. Building requires Unreal Engine 5.4 and the matching Visual Studio C++ toolchain on a Windows build machine.

## First milestone
Create a small playable vertical slice: one frozen lake, first-person movement, one ice hole, one rod, one fish species, a basic catch loop, local save/load and scalable graphics settings. Multiplayer follows after the core gameplay loop is stable.

## Performance constraints
The development baseline is 8 GB RAM and a Radeon RX 470. Avoid making Nanite/Lumen mandatory. Provide low scalability settings, conservative texture memory, simple shadow options and an adjustable resolution scale.

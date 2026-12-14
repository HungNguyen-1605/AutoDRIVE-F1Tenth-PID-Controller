# F1TENTH Autonomous Racing on AutoDRIVE **Track 2** — Dijkstra + PCHIP + Pure Pursuit / PID

Autonomous lap-racing for the **F1TENTH** car in the **AutoDRIVE Simulator (Track 2)** using **ROS 2 Humble**.

The car follows a pre-planned racing path with a **Pure Pursuit** steering controller and a **feedforward + PID** speed controller, and completes **10 consecutive laps without a single collision at ~39 s per lap**.

> This project is built on top of the excellent
> [shirleyesquibel53/f1tenth_pid_controller](https://github.com/shirleyesquibel53/f1tenth_pid_controller)
> (Dijkstra planner + PCHIP smoothing + trajectory-tracking controller). The original was tuned
> for the default AutoDRIVE map. This repository **ports it to Track 2**, fixes the problems that
> appear on a tighter, curvier track, and documents a step-by-step tuning process that anyone can
> reproduce. All credit for the original architecture goes to the original author.

---

## 🎥 Demo
 **[ROSBAG FILE](https://drive.google.com/file/d/1oA7JJCalA60CRJQn6QdqnGlqLIMQYsyl/view?usp=sharing)**

**[10 CONSECUTIVE LAPS ON TRACK 2 WITHOUT COLLISION (FULL RUN + TERMINAL WITH LAP TIMES](https://youtu.be/XzDlDl-6O2I)**

**AUTODRIVE SIMULATOR — TRACK 2 OVERVIEW WITH THE CAR AT THE SPAWN POSITION**

<img width="1853" height="1007" alt="image" src="https://github.com/user-attachments/assets/c45d406a-dd24-4dc2-ba15-bae89f38eb36" />


**TRACK 2 MAP (SLAM) WITH THE PLANNED PATH OVERLAID (RAW DIJKSTRA VS SMOOTHED PCHIP)**

<img width="509" height="842" alt="path_overlay" src="https://github.com/user-attachments/assets/6f5bab72-3cf4-4015-915d-87855e5aa279" />





---

## 🏁 Results

| Metric | Value |
|---|---|
| Track | AutoDRIVE **Track 2** (F1TENTH) |
| Laps completed | **10 / 10** consecutive, **0 collisions** |
| Best lap | **38.8 s** |
| Average lap (laps 2–10) | **39.4 s** |
| Total time (10 laps) | **403.7 s** |
| Path length | ~37 m (374 waypoints, 0.1 m spacing) |
| Average speed | ~0.95 m/s |

> Lap 1 is slower (49.2 s) because the car starts from a standstill at the spawn point.
> Laps 2–10 are flying laps.

### 📋 Run log (final configuration)

Raw output of the controller node for the official 10-lap run
(file: [`logs/run_10laps_final.txt`](logs/run_10laps_final.txt)):

```text
[pid_controller_node]: Loop closed: 0 tail point(s) trimmed, 6 bridge point(s) inserted over a gap of 0.75 m in "hermite" mode (bridge curvature 1.51 1/m, tail 1.30 1/m, joint kink 0°). Final path: 374 points.
[pid_controller_node]: Trajectory loaded from CSV: 374 points (/home/<user>/f1tenth_pid_controller/waypoints/smoothed_path.csv)
[pid_controller_node]: 🏁 Lap 1 completed | time: 49.200 s
[pid_controller_node]: 🏁 Lap 2 completed | time: 38.800 s  ⭐ best time
[pid_controller_node]: 🏁 Lap 3 completed | time: 39.400 s
[pid_controller_node]: 🏁 Lap 4 completed | time: 39.700 s
[pid_controller_node]: 🏁 Lap 5 completed | time: 39.100 s
[pid_controller_node]: 🏁 Lap 6 completed | time: 39.100 s
[pid_controller_node]: 🏁 Lap 7 completed | time: 39.500 s
[pid_controller_node]: 🏁 Lap 8 completed | time: 39.500 s
[pid_controller_node]: 🏁 Lap 9 completed | time: 39.700 s
[pid_controller_node]: 🏁 Lap 10 completed | time: 39.700 s
```

### ⚙️ Parameters used for that run

All values below are in [`src/f1tenth_pid_controller/config/pid_params.yaml`](src/f1tenth_pid_controller/config/pid_params.yaml) (the package default).

| Group | Parameter | Value | Original repo | Why it changed |
|---|---|---|---|---|
| Steering | `use_pure_pursuit` | `true` | `true` | — |
| Steering | `min_lookahead_m` | **1.7** | 1.3 | More stable at higher speed in Track 2's S-curves |
| Steering | `lookahead_speed_gain` | 1.0 | 1.0 | — |
| Steering | `steering_sign` | 1.0 | 1.0 | Verified on Track 2 |
| Latency | `latency_compensation` / `max_prediction_sec` | `true` / 0.8 | same | — |
| Speed profile | `base_speed` | **1.5** m/s | 1.1 | Target on straights |
| Speed profile | `min_speed` | **0.95** m/s | 0.80 | Target in the tightest corners (main lap-time lever) |
| Speed profile | `curvature_gain` | **0.5** | 3.0 | Track 2 is ~80 % curves; a high gain pinned the whole lap at `min_speed` |
| Speed profile | `speed_lookahead_m` | **2.5** m | 1.2 | Start slowing down earlier before a corner |
| Throttle | `throttle_feedforward_per_mps` | **0.05** | 0.16 | Measured on Track 2 (car is ~3× more sensitive to throttle) |
| Throttle | `max_throttle` | **0.10** | 0.45 | Hard speed cap ≈ 1.7–2 m/s |
| Throttle | `min_throttle` | **0.035** | 0.0 | Keeps momentum; prevents the stop-and-go cycle |
| Throttle | `kp_speed` / `ki_speed` / `kd_speed` | **0.06 / 0 / 0** | 0.25 / 0.02 / 0.02 | Smooth throttle; no integral wind-up at launch |
| Speed estimate | `speed_window_sec` | **1.0** s | 1.5 | Faster reaction of the speed estimate |
| Circuit closing | `loop_bridge_mode` | **`hermite`** | `straight` | 0° kink at the start/finish joint on Track 2 |

---

## ✨ What is different from the original repository

| Change | Why |
|---|---|
| Track 2 map (`Track2_walled.yaml/.pgm`) + new start/goal in `demo_launch.py` | The original only supports the default AutoDRIVE map |
| Planner output post-processed with **`scripts/shift_path.py`** | On Track 2 the centre-line passes ~0.25 m from a wall in two places; the script shifts those segments sideways with a smooth taper |
| **Re-tuned throttle model** (feedforward 0.16 → 0.05) | The Track 2 build accelerates much harder; the original values made the car reach 2 m/s and crash in the first corner |
| `min_throttle` > 0 and soft speed PID | Removes a "stop → full throttle → coast → stop" oscillation |
| Curvature-based speed profile re-scaled | With the original gain the target speed was clipped to the minimum on the whole lap |
| Tuning journey documented step by step (see below) | Shows how each parameter was chosen |

---

## 📂 Repository structure

```text
.
├── README.md
├── logs/                          # Controller log (lap times) of the final 10-lap run
│   └── run_10laps_final.txt
├── scripts/
│   ├── shift_path.py              # NEW: shift path segments away from walls
│   ├── pick_start_goal.py         # Click start/goal on the inflated map
│   ├── plot_waypoints.py          # Plot map + waypoints to a PNG
│   ├── visualize_map.py           # Map with world-coordinate grid
│   ├── collision_lap_monitor.py   # Independent lap / collision monitor
│   ├── plot_path_shift.py         # Figure: planner path vs shifted path + wall clearance
│   └── plot_tuning_lap_times.py   # Figure: lap time per tuning step
├── waypoints/
│   ├── smoothed_path.csv          # FINAL Track 2 path used by the controller (default)
│   ├── track2_smoothed.csv        # Planner output before shifting
│   └── smoothed_path_author.csv   # Path of the original repo (default map)
└── src/
    ├── autodrive_ros2/autodrive_f1tenth/  # ROS 2 bridge to the simulator (Socket.IO on port 4567)
    ├── f1tenth_global_planner/    # ROS 2 package – mapping, Dijkstra, PCHIP smoothing, TF broadcaster
    │   ├── launch/demo_launch.py  # Uses the Track 2 map
    │   └── maps/Track2_walled.{yaml,pgm}
    └── f1tenth_pid_controller/    # ROS 2 package – Pure Pursuit + speed PID controller
        └── config/pid_params.yaml # FINAL parameters (lv7)
```

---

## 🔧 Requirements

| Item | Version / note |
|---|---|
| OS | Ubuntu 22.04 |
| ROS 2 | Humble (`ros-humble-desktop`) |
| Simulator | AutoDRIVE Simulator **Track 2** build (`Track2_F1Tenth.x86_64`) |
| ROS 2 bridge | `autodrive_f1tenth`, **included in this repo** (`src/autodrive_ros2/autodrive_f1tenth`) |
| Python | System Python 3.10 (`/usr/bin/python3`), **no virtual environment** |
| Socket.IO | `python-socketio==4.2.0`, `python-engineio==3.13.0` (exact versions) |

> This repository assumes the workspace is `~/autodrive_ws` and this repository is cloned to
> `~/f1tenth_pid_controller`.

---

## 🚀 Installation (copy & paste)

### 1. System dependencies

```bash
sudo apt update

sudo apt install -y \
  python3-pip \
  ros-humble-nav2-map-server \
  ros-humble-nav2-lifecycle-manager \
  ros-humble-slam-toolbox \
  ros-humble-rviz2 \
  ros-humble-tf2-ros \
  ros-humble-tf2-geometry-msgs \
  ros-humble-tf-transformations \
  ros-humble-cv-bridge \
  python3-transforms3d \
  python3-opencv \
  python3-numpy \
  python3-scipy \
  python3-matplotlib \
  python3-pil \
  python3-yaml
```

### 2. Python dependencies of the bridge

> ⚠️ **The Socket.IO versions must be pinned.** The AutoDRIVE simulator speaks the old
> Socket.IO / Engine.IO v3 protocol. With the latest `python-socketio` (5.x) the simulator shows
> "connected" but the bridge silently rejects it: no data arrives, `/ips` is never published and
> the car does not move. Use exactly `python-socketio==4.2.0` and `python-engineio==3.13.0`.

> ℹ️ **No virtual environment.** ROS 2 Humble runs every Python node with the system interpreter
> `/usr/bin/python3`, so the packages must be installed for that interpreter (`--user` puts them in
> `~/.local`, which it reads). Packages installed only inside a venv are **not** seen by
> `ros2 launch` / `ros2 run`. If you followed an older guide that used a venv, run `deactivate`
> first and remove any `source <venv>/bin/activate` line from `~/.bashrc`.

```bash
deactivate 2>/dev/null; true
```

```bash
/usr/bin/python3 -m pip uninstall -y python-socketio python-engineio
```

```bash
/usr/bin/python3 -m pip install --user \
  gevent \
  gevent-websocket \
  python-socketio==4.2.0 \
  python-engineio==3.13.0 \
  attrdict3
```

(`attrdict3` replaces `attrdict`, which the bridge imports but which no longer works on Python 3.10.)

**Verify**

```bash
/usr/bin/python3 -c "import socketio, engineio, geventwebsocket, attrdict, cv_bridge, tf_transformations; print('socketio', socketio.__version__, '| engineio', engineio.__version__)"
```

Expected: `socketio 4.2.0 | engineio 3.13.0`.

### 3. Clone **into `~/f1tenth_pid_controller`**

> ⚠️ Keep the folder name `f1tenth_pid_controller`. The launch files look for the waypoints in
> `~/f1tenth_pid_controller/waypoints/` — a different folder name means the controller cannot
> find the path.

```bash
git clone https://github.com/HungNguyen-1605/AutoDRIVE-F1Tenth-PID-Controller.git ~/f1tenth_pid_controller
```

### 4. Link the packages into the workspace and build

```bash
mkdir -p ~/autodrive_ws/src
cd ~/autodrive_ws/src
ln -sfn ~/f1tenth_pid_controller/src/autodrive_ros2/autodrive_f1tenth autodrive_f1tenth
ln -sfn ~/f1tenth_pid_controller/src/f1tenth_global_planner f1tenth_global_planner
ln -sfn ~/f1tenth_pid_controller/src/f1tenth_pid_controller f1tenth_pid_controller
```

> ⚠️ If `~/autodrive_ws/src` already contains **another** copy of `autodrive_f1tenth` or
> `f1tenth_global_planner` (for example the whole `autodrive_ros2` folder from the AutoDRIVE devkit),
> colcon refuses to build ("Duplicate package names"). Disable the old one with
> `touch ~/autodrive_ws/src/<old_folder>/COLCON_IGNORE`.

```bash
cd ~/autodrive_ws
source /opt/ros/humble/setup.bash
colcon build --symlink-install --packages-select autodrive_f1tenth f1tenth_global_planner f1tenth_pid_controller
source install/setup.bash
grep -qxF "source ~/autodrive_ws/install/setup.bash" ~/.bashrc || echo "source ~/autodrive_ws/install/setup.bash" >> ~/.bashrc
```

### 5. Check

```bash
ros2 pkg executables autodrive_f1tenth
ros2 pkg executables f1tenth_global_planner
ros2 pkg executables f1tenth_pid_controller
head -1 ~/autodrive_ws/install/autodrive_f1tenth/lib/autodrive_f1tenth/autodrive_incoming_bridge
```

Expected:

```text
autodrive_f1tenth autodrive_incoming_bridge
autodrive_f1tenth autodrive_outgoing_bridge
autodrive_f1tenth teleop_keyboard
f1tenth_global_planner global_planner_node
f1tenth_global_planner path_smoother_node
f1tenth_global_planner sim_tf_broadcaster_node
f1tenth_pid_controller pid_controller_node
#!/usr/bin/python3
```

The last line must be `#!/usr/bin/python3`. If it points into a venv, run `deactivate`,
delete `~/autodrive_ws/build/autodrive_f1tenth` and `~/autodrive_ws/install/autodrive_f1tenth`, and build again.

---


## Most important: 
[Downloading Simulation including Track2 map](https://youtu.be/Xj5lUhft28Q) and extract it in Downloads folder in order to run below commands correctly

## ▶️ Run: 10 autonomous laps


**T1 — Simulator**

```bash
cd ~/Downloads/AutoDRIVE_Linux && ./Track2_F1Tenth.x86_64
```

> Click **Low Quality** in the simulator menu. Rendering load delays the position messages and is the
> #1 cause of crashes.

**T2 — ROS 2 bridge**

```bash
cd ~/autodrive_ws && source install/setup.bash
ros2 launch autodrive_f1tenth simulator_bringup_headless.launch.py
```

(`simulator_bringup_rviz.launch.py` does the same and also opens RViz; RViz is not needed for driving.)

This terminal keeps running and does not return to the prompt — that is normal, the bridge waits
for the simulator. As soon as the simulator connects it prints `Connected!`, then one
`UNITY DATA KEYS: [...]` line per message. **If it prints nothing after the simulator says
"connected", the Socket.IO versions are wrong — see step 2 of the installation.**

**T3 — Vehicle TF** (`map → f1tenth_1`, built from `/ips` + `/imu`)

```bash
cd ~/autodrive_ws && source install/setup.bash
ros2 run f1tenth_global_planner sim_tf_broadcaster_node
```

**T4 — Controller (log saved to a time-stamped file)**

```bash
cd ~/autodrive_ws && source install/setup.bash

ros2 launch f1tenth_pid_controller pid_control_launch.py 2>&1 \
  | grep --line-buffered -v -e TF_OLD_DATA -e buffer_core -e "Possible reasons" \
  | tee ~/pid_log_$(date +%m%d_%H%M).txt #use to record every topics that are sent to TF (the car in the simulation)
```

Finally press **Reset** and then **Autonomous** in the simulator. One line is printed per lap:

```text
[pid_controller_node]: 🏁 Lap 2 completed | time: 38.800 s  ⭐ best time
```

After the run (`Ctrl+C` in T4): You will see a file was created in home, as the picture below show, the txt was named `pid_log_1215_2130.txt`

<img width="400" height="400" alt="image" src="https://github.com/user-attachments/assets/4ea3c9c7-f548-44eb-babd-9045aad12825" />

Or you can use this command to reveal it
```bash
grep "Lap" $(ls -t ~/pid_log_*.txt | head -1)
```
### [Instruction Video](https://youtu.be/J2skkmJEfh0) 


### Live tuning while the car is driving

```bash
ros2 param set /pid_controller_node debug_logging true     # per-cycle telemetry in the log
ros2 param set /pid_controller_node min_speed 1.0          # corner speed
ros2 param set /pid_controller_node min_lookahead_m 1.8    # steering stability
```

`ros2 param set` changes are lost when the node restarts. To keep them, edit `src/f1tenth_pid_controller/config/pid_params.yaml` and rebuild.

### Check that everything is running correctly

```bash
ros2 topic hz /autodrive/f1tenth_1/ips          # position stream from the simulator
ros2 run tf2_ros tf2_echo map f1tenth_1         # must print a transform
ros2 param get /pid_controller_node min_speed   # 0.95 with the final parameters
```
<img width="905" height="1041" alt="image" src="https://github.com/user-attachments/assets/819cbe56-233c-4a7e-847b-27f282d7fd1b" />

---

## 🧠 How it works

### 1. Mapping (SLAM Toolbox)

Track 2 was mapped by driving the car manually with `teleop_keyboard` while running SLAM Toolbox, then
saved with `map_saver_cli`. A short **virtual wall** was drawn on a copy of the map
(`Track2_walled.pgm`) right behind the start line, so the planner is forced to go around the whole
circuit instead of taking a shortcut to a goal that is geometrically close to the start.
The virtual wall only exists in the image, not in the simulator.

**[ADD IMAGE] TRACK 2 SLAM MAP WITH THE VIRTUAL WALL HIGHLIGHTED**

### 2. Global planning — Dijkstra (`global_planner_node`)

- Obstacles are **inflated** by the robot radius (`robot_radius = 0.20 m`).
- The grid becomes an 8-connected graph searched with **Dijkstra**.
- A **lane-centering penalty** `5.0 / (distance_to_wall + 0.1)` keeps the path away from walls.
- `start` is `(x = 0.105, y = -8.145)`, on the start/finish line of Track 2,
  and `goal` is `(x = 0.855, y = -8.145)`, just on the other side of the virtual wall. Both are set in
  `demo_launch.py`; the first waypoint of `smoothed_path.csv` is the start point.

### 3. Smoothing — Douglas–Peucker + PCHIP (`path_smoother_node`)

The raw zig-zag grid path is simplified, then interpolated with a **PCHIP spline** (no overshoot in tight
corners) and re-sampled every **0.1 m**. Output CSV format (4 columns, header required):

```text
index,x,y,yaw_rad
0,-0.0080,-7.9910,2.78600
1,-0.1017,-7.9562,2.77590
```

> ⚠️ The controller reads `x` from column **2** and `y` from column **3**. A CSV with only `x,y,yaw`
> is silently mis-read (y becomes x) and the car drives an invalid path.

**[ADD IMAGE] RAW DIJKSTRA PATH VS PCHIP-SMOOTHED PATH ON TRACK 2**

### 4. Path post-processing — `scripts/shift_path.py` (new)

On Track 2 the centred path passes very close to a wall in two places (indices ~125–155 and the S-curve
~300–340). At higher speed the car drifted into those walls. Instead of slowing down the whole lap, those
segments are **shifted sideways along the path normal**, with a 1 m cosine taper on both ends so no kink is
introduced:

```bash
python3 scripts/shift_path.py waypoints/track2_smoothed.csv waypoints/smoothed_path.csv \
  125:155:+0.12  300:314:-0.10  328:340:+0.12
```

`start:end:offset` — offset in metres, **positive = left** in the driving direction.

![Original vs shifted path in the narrow section and the S-curve](docs/media/track2_path_shift.png)

*Dashed grey: planner output (`track2_smoothed.csv`). Blue: final shifted path (`smoothed_path.csv`). In the narrow section (idx 125–155) the minimum wall clearance grows from 0.35 m to 0.47 m (distance from each waypoint to the nearest occupied cell of `track2.pgm`). Figure generated with `scripts/plot_path_shift.py`.*

### 5. Controller (`pid_controller_node`)

- **Circuit closing**: the open start→goal path is turned into a loop with a **Hermite bridge**
  (0° kink at the joint), so the car can lap forever.
- **Latency compensation**: `/ips` arrives irregularly (gaps up to ~0.8 s), so the pose is projected
  forward with a bicycle model before computing errors.
- **Steering — Pure Pursuit**: `delta = atan2(2·L·sin(alpha), Ld)` with `Ld = max(1.7 m, v)`.
- **Speed target**: `v_target = clip(1.5 / (1 + 0.5·kappa_ahead), 0.95, 1.5)` where `kappa_ahead` is the
  maximum curvature in the next 2.5 m, so the car slows down *before* a corner.
- **Throttle**: `throttle = 0.05·v_target + PID(v_target − v_est)`, clipped to `[0.035, 0.10]`.
- **Safety**: if the TF is older than 1.5 s the car stops (`Stale TF … stopping for safety`); a lap counter
  uses the first waypoint as the finish line.

---

## 🛠️ Tuning journey (Track 2)

Every row is a real run. Only the log of the final run (step 9) is kept in [`logs/`](logs/).

| Step | Key change | Result | Lesson |
|---|---|---|---|
| 0 | Original parameters, CSV with 3 columns | Crash after ~2 m | The CSV must have 4 columns (`index,x,y,yaw_rad`) |
| 1 | Correct CSV, original throttle | Crash in first corner at 2.2 m/s | Track 2 build is far more throttle-sensitive |
| 2 | `max_throttle 0.08`, `ki_speed 0` | 1 lap, **99 s** (stop-and-go) | `kp_speed` too high → throttle only 0 or max |
| 3 | `kp_speed 0.06`, `min_throttle 0.04` | 10 laps, **53 s** ✅ | Smooth speed loop = stable |
| 4 | Lookahead 1.8, faster | Crash at the S-curve | Long lookahead cuts corners next to wall ends |
| 5 | `curvature_gain 4.5`, lookahead 1.6 | **39.5 s**, minor drifts | Slowing early for corners works |
| 6 | Feedforward 0.065, faster straights | Stuck against wall at idx 147 | The path itself was too close to the wall |
| 7 | `shift_path.py` +12 cm, feedforward 0.05 | 55 s, no contact | Path fix solved the narrow section |
| 8 | `curvature_gain 0.7` | 47.5 s, very smooth | High gain was pinning speed to the minimum |
| 9 | `min_speed 0.95`, S-curve shifted | **38.8 s best, 10 laps** ✅ | Corner speed is the main lap-time lever |

![Lap time per tuning step](docs/media/tuning_lap_times.png)

---

## 🗺️ Using your own track or path

1. Map the track with SLAM Toolbox and save it (`.yaml` + `.pgm`).
   Follow the step-by-step tutorial
   **[Generating a 2D Map of the F1TENTH in AutoDRIVE Using SLAM Toolbox](https://github.com/nabihandres/AUTODRIVE/blob/main/Tutorial%203%3A%20Simultaneous%20Localization%20and%20Maping.md)**
   ([nabihandres/AUTODRIVE](https://github.com/nabihandres/AUTODRIVE)), plus the
   [video instruction](https://youtu.be/Q9O1vOh01fw) and [how to edit the map correctly](https://youtu.be/yDjIk3wOqu0).
   Differences when you use it with this repository:
   - **Skip `source venv/bin/activate`** — this repository runs everything with the system Python
     (see installation step 2).
   - **Skip the "copy and configure the parameters" section** — the configured file is already
     here: `src/config/mapper_params_online_async.yaml` (`odom_frame: map`, `map_frame: slam_map`,
     `base_frame: f1tenth_1`, `scan_topic: /autodrive/f1tenth_1/lidar`, `mode: mapping`). Launch with
     ```bash
     ros2 launch slam_toolbox online_async_launch.py \
       slam_params_file:=$HOME/f1tenth_pid_controller/src/config/mapper_params_online_async.yaml \
       use_sim_time:=true
     ```
   - Start the **Track 2** simulator (`./Track2_F1Tenth.x86_64`) instead of `AutoDRIVE Simulator.x86_64`.
2. Copy the map into `src/f1tenth_global_planner/maps/` and set `map_yaml_path`, `start_x/y` and
   `goal_x/y` in `src/f1tenth_global_planner/launch/demo_launch.py`
   (`python3 scripts/pick_start_goal.py <map.yaml> --radius 0.20` helps you click them).
3. Rebuild, then generate the path (no simulator needed):

   ```bash
   cd ~/autodrive_ws && colcon build --packages-select f1tenth_global_planner && source install/setup.bash
   ros2 launch f1tenth_global_planner demo_launch.py \
     waypoints_csv_path:=$HOME/f1tenth_pid_controller/waypoints/my_track.csv
   ```

4. Check it visually:

   ```bash
   python3 ~/f1tenth_pid_controller/scripts/plot_waypoints.py <map.yaml> \
     ~/f1tenth_pid_controller/waypoints/my_track.csv ~/f1tenth_pid_controller/waypoints/my_track.csv -o /tmp/path.png
   ```

5. Run the controller with it:

   ```bash
   ros2 launch f1tenth_pid_controller pid_control_launch.py \
     waypoints_csv_path:=$HOME/f1tenth_pid_controller/waypoints/my_track.csv
   ```

   The startup log must show a small gap and kink, e.g. `gap of 0.75 m ... joint kink 0°`.
   A kink above 25° means the goal point should be moved.

> ⚠️ Running `demo_launch.py` **without** `waypoints_csv_path:=` overwrites
> `waypoints/smoothed_path.csv` (the final Track 2 path). Restore it with
> `git checkout waypoints/smoothed_path.csv`.

### Tuning order that worked

1. Start slow (e.g. `min_speed 0.6`, `base_speed 0.8`, `max_throttle 0.08`) and enable `debug_logging`.
2. Make the speed **smooth** first (`kp_speed` small, `min_throttle` > 0, no `ki_speed`).
3. Calibrate the feedforward on a steady section: `throttle_feedforward_per_mps ≈ thr / v_est`.
4. If the car touches a wall at the same index every lap, **shift the path** there instead of slowing down.
5. Raise `min_speed` in 0.05 steps; stop when `max |e_y|` exceeds ~0.35 m:

   ```bash
   awk -F'e_y=' '/idx=/{split($2,a," ");v=a[1]+0;if(v<0)v=-v;if(v>m)m=v} END{print "max |e_y| =",m," m"}' ~/pid_log_*.txt
   ```

---

## 🔧 Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| `No executable found` | Old build or duplicate package | `rm -rf ~/autodrive_ws/build/f1tenth_* ~/autodrive_ws/install/f1tenth_*` and rebuild |
| `Duplicate package names not supported` | Two `f1tenth_global_planner` in `src/` | `touch <old_folder>/COLCON_IGNORE` |
| `package not found` | Workspace not sourced | `source ~/autodrive_ws/install/setup.bash` |
| `Could NOT load the trajectory` | Wrong path or 3-column CSV | Check the path in the log and the 4-column format |
| `No transform map -> f1tenth_1` | T3 not running / bridge not publishing | Start `sim_tf_broadcaster_node`, check `ros2 topic hz /autodrive/f1tenth_1/ips` |
| `Stale TF ... stopping for safety` repeatedly | Simulator lagging or frozen | Low Quality mode, close RViz and heavy apps |
| Simulator shows "connected" but T2 prints nothing, `/ips` has no data | `python-socketio` 5.x installed | Install `python-socketio==4.2.0 python-engineio==3.13.0` (installation step 2) and restart T2 |
| `ModuleNotFoundError` (e.g. `socketio`, `gevent`) in T2 | Packages installed only inside a venv | Install them for `/usr/bin/python3` (installation step 2), no venv |
| Car does not move | Autonomous mode off | Press **Autonomous** in the simulator |
| `Address already in use: 4567` | Old bridge still running | `sudo fuser -k 4567/tcp` |
| YAML edit has no effect | The node reads the copy in `install/` | `colcon build --packages-select f1tenth_pid_controller` or use `params_file:=` |
| Log file is empty after `Ctrl+C` | `grep` buffering | Use `grep --line-buffered` (as in the commands above) |
| Car turns the wrong way | Steering sign | `ros2 param set /pid_controller_node steering_sign -1.0` |

---

## 📌 Known limitations

- `/ips` arrives irregularly (up to ~0.8 s gaps). This, not grip, limits the top speed: at 1.5 m/s the car
  drives ~1.2 m "blind" during a gap.
- The car has no active braking (throttle ≥ 0), so it can only slow down by lifting off.
- The path is a **centre-line** with local shifts, not an optimal racing line. A minimum-curvature racing
  line is the next step to go significantly faster.


---

## 🙏 Credits

- Original planner + controller: **Shirley Andrea** —
  [shirleyesquibel53/f1tenth_pid_controller](https://github.com/shirleyesquibel53/f1tenth_pid_controller)
- Simulator: [AutoDRIVE Ecosystem](https://github.com/Tinker-Twins/AutoDRIVE)
- SLAM mapping tutorial: [nabihandres/AUTODRIVE](https://github.com/nabihandres/AUTODRIVE)
- Track 2 port, path post-processing, re-tuning and documentation: **Hung Nguyen** ([@HungNguyen-1605](https://github.com/HungNguyen-1605))

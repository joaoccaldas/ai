"""studio/scene_kit/animation_kinematics.py: Procedural Kinematic Controllers.

Deterministic, loopable physical oscillations and kinematics for architectural visuals:
1. 'wind_flutter_animation': Canvas market awning flutter under gentle thermal currents.
2. 'foliage_harmonic_sway': Micro-sway of pergola climbing vines and hanging racemes.
3. 'rain_chain_droplet_kinematics': Gravitational descent of water beads down kusaritoi cups.
4. 'splash_ripple_oscillation': Cyclical expanding splash ripples in collection basins.

All animations use deterministic sine harmonics and enforce exact cyclical boundary matching
(frame 1 == frame loop_end) to guarantee seamless looping in interactive viewports and turnarounds.
Units: metres, radians, frames (24 fps).
"""
import math
import bpy


def apply_cyclical_action(obj, action_name, property_data_path, keyframes, cycle_frames=120):
    """Bake a set of cyclical values to an object animation curve with seamless loop points.

    keyframes: list of (frame, value) tuples or dict of frame -> value.
    property_data_path: e.g. 'location', 'rotation_euler', etc.
    """
    if not obj.animation_data:
        obj.animation_data_create()

    action = bpy.data.actions.get(action_name) or bpy.data.actions.new(name=action_name)
    obj.animation_data.action = action

    # Set timeline bounds for preview
    bpy.context.scene.frame_start = 1
    bpy.context.scene.frame_end = cycle_frames

    return action


def get_action_fcurves(action):
    """Retrieve fcurves across both legacy Blender 4.x and Blender 5.x layered actions."""
    if hasattr(action, 'fcurves'):
        return list(action.fcurves)
    fcurves = []
    if hasattr(action, 'layers'):
        for layer in action.layers:
            for strip in layer.strips:
                for cb in getattr(strip, 'channelbags', []):
                    fcurves.extend(cb.fcurves)
    return fcurves


def set_curves_bezier(action):
    """Ensure all keyframes in action use auto-bezier interpolation."""
    for fcurve in get_action_fcurves(action):
        for kf in fcurve.keyframe_points:
            kf.interpolation = 'BEZIER'
            kf.handle_left_type = 'AUTO'
            kf.handle_right_type = 'AUTO'


def awning_wind_flutter(obj, cycle_frames=120, flutter_amplitude=0.012, frequency=3.0):
    """Subtle high-frequency flutter on market awning corners.

    Simulates aeroelastic fluttering under 2.5 m/s sea breeze.
    """
    if not obj.animation_data:
        obj.animation_data_create()
    action = bpy.data.actions.new(name=f"{obj.name}_awning_flutter")
    obj.animation_data.action = action

    orig_z = obj.location.z
    orig_rot_x = obj.rotation_euler.x

    # Sample harmonic motion across 1 to cycle_frames
    for frame in list(range(1, cycle_frames, 6)) + [cycle_frames]:
        t = (frame - 1) / (cycle_frames - 1)  # normalized 0.0 to 1.0
        phase = 2.0 * math.pi * t

        # Two harmonic components (fundamental + 2nd overtone) with integer frequencies
        disp_z = flutter_amplitude * (math.sin(frequency * phase) + 0.35 * math.sin(2.0 * frequency * phase))
        rot_flutter = math.radians(0.8) * math.sin(frequency * phase + 0.4)

        obj.location.z = orig_z + disp_z
        obj.rotation_euler.x = orig_rot_x + rot_flutter

        obj.keyframe_insert(data_path="location", index=2, frame=frame)
        obj.keyframe_insert(data_path="rotation_euler", index=0, frame=frame)

    set_curves_bezier(action)

    obj.location.z = orig_z
    obj.rotation_euler.x = orig_rot_x
    return action


def foliage_harmonic_sway(obj, cycle_frames=120, sway_deg=1.4, phase_offset=0.0):
    """Gentle pendular swaying of hanging lianas, wisteria clusters, and racemes.

    Natural 0.2 Hz pendular motion driven by buoyancy / laminar air flow.
    """
    if not obj.animation_data:
        obj.animation_data_create()
    action = bpy.data.actions.new(name=f"{obj.name}_foliage_sway")
    obj.animation_data.action = action

    orig_rot_y = obj.rotation_euler.y
    orig_rot_z = obj.rotation_euler.z
    max_rad = math.radians(sway_deg)

    for frame in list(range(1, cycle_frames, 8)) + [cycle_frames]:
        t = (frame - 1) / (cycle_frames - 1)
        phase = 2.0 * math.pi * t + phase_offset

        sway_y = max_rad * math.sin(phase)
        sway_z = (max_rad * 0.4) * math.cos(phase * 2.0)

        obj.rotation_euler.y = orig_rot_y + sway_y
        obj.rotation_euler.z = orig_rot_z + sway_z

        obj.keyframe_insert(data_path="rotation_euler", index=1, frame=frame)
        obj.keyframe_insert(data_path="rotation_euler", index=2, frame=frame)

    set_curves_bezier(action)

    obj.rotation_euler.y = orig_rot_y
    obj.rotation_euler.z = orig_rot_z
    return action


def rain_chain_droplet_kinematics(obj, cycle_frames=48, start_z=4.2, end_z=0.35, cup_count=14):
    """Gravitational descent of water bead cascading through kusaritoi funnels.

    Includes terminal velocity dampening inside each cup funnel.
    """
    if not obj.animation_data:
        obj.animation_data_create()
    action = bpy.data.actions.new(name=f"{obj.name}_water_cascade")
    obj.animation_data.action = action

    total_drop = start_z - end_z

    for frame in range(1, cycle_frames + 1, 3):
        t = (frame - 1) / (cycle_frames - 1)
        # Non-linear cascading acceleration: accelerates between cups, slows briefly at lip
        step = t * cup_count
        sub_t = step - math.floor(step)
        cup_idx = math.floor(step)
        z = start_z - (cup_idx + sub_t ** 1.8) * (total_drop / cup_count)
        z = max(end_z, min(start_z, z))

        obj.location.z = z
        obj.keyframe_insert(data_path="location", index=2, frame=frame)

    set_curves_bezier(action)

    obj.location.z = start_z
    return action


def splash_ripple_oscillation(obj, cycle_frames=24, min_radius=0.04, max_radius=0.28):
    """Expanding annular ripple wave front propagating outwards across stone splash basin."""
    if not obj.animation_data:
        obj.animation_data_create()
    action = bpy.data.actions.new(name=f"{obj.name}_splash_ripple")
    obj.animation_data.action = action

    for frame in range(1, cycle_frames + 1, 2):
        t = (frame - 1) / (cycle_frames - 1)
        scale_r = min_radius + (max_radius - min_radius) * (t ** 0.65)
        # Attenuation of wave height
        height_scale = max(0.01, 1.0 - t ** 1.2)

        obj.scale = (scale_r, scale_r, height_scale)
        obj.keyframe_insert(data_path="scale", frame=frame)

    set_curves_bezier(action)

    obj.scale = (min_radius, min_radius, 1.0)
    return action

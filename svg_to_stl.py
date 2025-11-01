import bpy
import os
from mathutils import Vector

# --- Configuration: YOU MUST CHANGE THESE ---

# 1. Set the FULL path to the .svg file you just created
#    (Use / or \\ for paths, not a single \)
#
#    Example (Windows): "C:/Users/YourName/Downloads/burnaby_lake.svg"
#    Example (Mac):     "/Users/YourName/Downloads/burnaby_lake.svg"
#
svg_file_path = "./burnaby.svg"

# 2. Set the FULL path where you want to save the final .stl file
#    This file will be ready for 3D printing.
#
#    Example (Windows): "C:/Users/YourName/Desktop/burnaby_lake_3D.stl"
#    Example (Mac):     "/Users/YourName/Desktop/burnaby_lake_3D.stl"
#
stl_file_path = "./burnaby_lake_3D.stl"

# 3. Set the desired thickness (in meters)
model_thickness = 0.005 # 5mm thick

# --- End of Configuration ---


# --- 1. Check if the SVG file exists ---
if not os.path.exists(svg_file_path):
    print(f"Error: File not found! Check your path: {svg_file_path}")
    exit(1)

print(f"Found SVG file: {svg_file_path}")
print(f"File size: {os.path.getsize(svg_file_path)} bytes")

# --- 2. Clear the Scene ---
bpy.ops.object.select_all(action='DESELECT')
bpy.ops.object.mode_set(mode='OBJECT')
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()

# --- 3. Import the SVG File ---
bpy.ops.import_curve.svg(filepath=svg_file_path)

# --- 4. Process the Imported Objects ---
# Get all curve objects in the scene
imported_objects = [obj for obj in bpy.context.scene.objects if obj.type == 'CURVE']
if not imported_objects:
    print("Error: SVG imported, but no curve objects were created. Is the SVG blank?")
    print("Current objects in scene:", [obj.name for obj in bpy.context.scene.objects])
    exit(1)

print(f"Successfully imported {len(imported_objects)} shapes from the SVG.")

# Select all imported objects
bpy.ops.object.select_all(action='DESELECT')
for obj in imported_objects:
    obj.select_set(True)

for obj in imported_objects:
    # Ensure it's a curve object
    if obj.type == 'CURVE':
        # --- Make it 3D ---
        obj.data.dimensions = '3D'
        
        # --- Fill the curves ---
        # This turns the outlines into solid, filled-in shapes
        obj.data.fill_mode = 'FULL'  # Changed from 'BOTH' to 'FULL'
        
        # --- Add Extrusion (Thickness) ---
        obj.data.extrude = model_thickness
        
        # (Optional) Add a bevel for a smoother edge
        # obj.data.bevel_depth = 0.0005
        # obj.data.bevel_resolution = 2

# --- 5. Add a Platform Base ---
# Calculate the bounds of all curves
min_x = min_y = float('inf')
max_x = max_y = float('-inf')

for obj in imported_objects:
    bbox_corners = [obj.matrix_world @ Vector(corner) for corner in obj.bound_box]
    for corner in bbox_corners:
        min_x = min(min_x, corner.x)
        max_x = max(max_x, corner.x)
        min_y = min(min_y, corner.y)
        max_y = max(max_y, corner.y)

# Add some padding to the platform
padding = 0.02  # 2cm padding
platform_thickness = 0.002  # 2mm thick platform

# Create the platform mesh - position it at the bottom of the extruded shapes
platform_verts = [
    Vector((min_x - padding, min_y - padding, -model_thickness)),
    Vector((max_x + padding, min_y - padding, -model_thickness)),
    Vector((max_x + padding, max_y + padding, -model_thickness)),
    Vector((min_x - padding, max_y + padding, -model_thickness)),
    Vector((min_x - padding, min_y - padding, -(model_thickness + platform_thickness))),
    Vector((max_x + padding, min_y - padding, -(model_thickness + platform_thickness))),
    Vector((max_x + padding, max_y + padding, -(model_thickness + platform_thickness))),
    Vector((min_x - padding, max_y + padding, -(model_thickness + platform_thickness))),
]

platform_faces = [
    [0, 1, 2, 3],  # top
    [4, 5, 6, 7],  # bottom
    [0, 4, 5, 1],  # front
    [1, 5, 6, 2],  # right
    [2, 6, 7, 3],  # back
    [3, 7, 4, 0],  # left
]

platform_mesh = bpy.data.meshes.new("Platform")
platform_obj = bpy.data.objects.new("Platform", platform_mesh)
bpy.context.scene.collection.objects.link(platform_obj)
platform_mesh.from_pydata(platform_verts, [], platform_faces)
platform_mesh.update()

# --- 6. Convert All Curves to a Mesh ---
# Reselect all the imported objects
bpy.ops.object.select_all(action='DESELECT')
for obj in imported_objects:
    obj.select_set(True)

# Set the first object as the active one for the conversion
bpy.context.view_layer.objects.active = imported_objects[0]
bpy.ops.object.convert(target='MESH')

# Add platform to selection
platform_obj.select_set(True)

# --- 6. Join All Parts into a Single Object ---
bpy.ops.object.join()
bpy.context.object.name = "3D_Printable_Map"

# --- 7. Export as STL for 3D Printing ---
bpy.ops.wm.stl_export(filepath=stl_file_path)

print(f"--- SUCCESS ---")
print(f"Model was created and saved to: {stl_file_path}")
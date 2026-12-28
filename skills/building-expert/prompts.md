# The two prompts this skill came from

Both were sent with the same reference image: a Blender viewport screenshot of a Japanese shrine (`example/reference.png`).

## Prompt 1

> Use the uploaded reference image as the source. Re-render the same 3D building model as a Blender viewport preview in solid mode with wireframe overlay. Apply a dark gray clay look, thin black topology lines, a neutral gray environment, and a floor grid. Preserve the model's exact structure, proportions, details, and viewpoint. 1:1

**What happened:** the model file wasn't available, so Claude restyled the 2D screenshot with filters (darkened it, edge lines, padded to square). The user did **not** want that. This led to prompt 2.

## Prompt 2 (the real spec)

> Using the uploaded reference image as a visual blueprint, recreate the entire 3D model from scratch in Blender with a 1:1 visual match to the reference.
> Build actual, editable 3D mesh geometry. Match the original structure, proportions, shapes, curvature, architectural details, component placement, and visible polygon topology as closely as possible.
> Once reconstructed, display the model with:
>
> * Blender solid viewport mode.
> * Dark gray clay shading.
> * Thin black wireframe edges.
> * Clean, realistic polygon topology.
> * Neutral gray background.
> * Visible floor grid.
> * The same camera angle and perspective as the reference.
> * A square 1:1 image aspect ratio.
>
> Do not edit, trace, restyle, or apply filters to the reference image. Do not search for an existing model file or require one. Construct the actual 3D geometry directly in Blender using the reference image.
> Ensure every visible component is physically modeled, editable, and viewable from multiple angles. Reconstruct hidden geometry logically where necessary.
> Save the completed model as a .blend file and provide a viewport preview of the reconstructed geometry.

**Lesson:** when someone gives a picture of a 3D building and asks for a Blender version, build real geometry. Never restyle the picture.

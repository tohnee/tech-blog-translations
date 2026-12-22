---
title: "Building a photorealistic browser game with GPT-6.3 Astra"
date: 2026-12-13
source: https://developers.openai.com/blog/building-afterlight-with-astra/
crawled: 2026-12-22
---

I wanted to see how far I could push [GPT-6.3 Astra](https://developers.openai.com/codex/whats-new/gpt-63-astra). Could it build a photorealistic place I could walk around in my browser? I asked it to implement [*global illumination*](https://en.wikipedia.org/wiki/Global_illumination) from first principles, accounting for both the light that falls directly on a surface and the light that bounces onto it from its surroundings.

For me, an abandoned building is a great test. There’s clutter everywhere, half the windowpanes are missing, and late in the afternoon the sun might come through a hole in the wall and hit a pile of rubble. I wanted to turn around and see the graffiti on that same wall lit by sunlight bouncing back off the floor.

Walking around the workshop Astra built for me, I started thinking about water. Imagine standing at the bottom of a drained municipal pool, looking down at the tall windows reflected in puddles at your feet.

Those reflections are the kind of detail I’d always struggled to get right with a model. Even with good textures, you can tell something’s off if wet tile and dry concrete catch the light the same way. What surprised me about GPT-6.3 Astra was how well it could apply what it knows about physics and math to the code in our rendering engine. I could describe what looked wrong, walk back into the room, and see what changed. That made it much faster to try out ideas.

The view from the top of the steps in Afterlight.

I shared Afterlight with [ChatGPT Sites](https://developers.openai.com/codex/sites), so you can [walk around the pool yourself](https://afterlight-piscine-des-ormes.openai.chatgpt.site/). I’d wear headphones.

You can already see global illumination at work from the top of the steps. The afternoon sun comes through the broken windows and falls in bright patches across the pool. The wall right under those windows is in deep shade, but some of the light bounces off the floor and back onto it.

Walk down into the basin, face that wall, and press G to switch bounced light off and on. On a touchscreen, use **Bounced light** in the pause menu. The sunlit patches stay bright. What changes is how well you can see the graffiti and the green of the tiles in the shade.

We used [Three.js](https://threejs.org/) for the meshes, cameras, and WebGL renderer. Astra wrote the lighting system for Afterlight, including a C++ [path tracer](https://pbr-book.org/4ed/Light_Transport_I_Surface_Reflection/Path_Tracing) to calculate those bounces ahead of time. It also wrote the JavaScript code and GLSL shaders that update the reflections in the puddles as you walk and estimate one bounce of light from your flashlight.

Jump to the prompt I’d start with today.

Sunlight hits the pool floor. Some of it bounces onto the wall and from there back into the room. [Global illumination](https://docs.godotengine.org/en/stable/tutorials/3d/global_illumination/introduction_to_global_illumination.html) accounts for both direct light and the indirect light that travels from one surface to another.

That’s why a white wall in the shade can pick up a green tint from sunlit tiles nearby. Under the stairs, where less of that light reaches it, the same wall looks darker. Those variations in color and brightness help you see the shape of the room.

With **baked lighting**, we calculate the light ahead of time and save the result. The sun in Afterlight stays put, so we can trace several bounces once and reuse the result as you walk. Cut a new hole in the roof and we’d have to bake it again.

With **real-time lighting**, we update the calculation as you play. Swing the flashlight from the tiles to the ceiling and the bounced light changes with it. To keep up, the engine estimates just one bounce for the flashlight.

## Getting to the first playable scene

Here’s what I asked Astra to build. I’ve edited the prompts from our conversation for length and clarity.

Astra started building the workshop and writing the lighting code. I was curious to see how far it had gotten.

### Steering Astra in Persistent mode

While Astra kept working in [Persistent mode](https://developers.openai.com/codex/long-running-work?surface=app#app-use-persistent-mode), I opened the local URL it gave me and walked around the workshop. The light felt flat, there was hardly any clutter, and the buildings I could see through the windows were pretty basic. I sent Astra that feedback and asked it to make the room bigger and put a drained swimming pool in it.

Persistent mode is the recommended way to run long tasks with GPT-6.3 Astra in Codex. It pushes Astra to work harder and longer, and you can ask questions or steer it as it goes. In this case I changed my mind about the whole building without starting over. I still wanted it to write the global illumination system from scratch.

### Turning a reference image into a playable pool

When I described the pool, Astra used [ChatGPT Images](https://developers.openai.com/codex/image-generation) to make the first image below and went straight to work. That image gave it a reference for where to put the steps and how the afternoon sun should come through the arched windows. I saw it in the transcript, liked it, and let Astra run.

The reference image Astra generated.

The same corner of the pool in Afterlight.

I’m still surprised by how close the two are. Look past the rusty handrail in both images. You can see the arched windows reflected in the little bit of water left at the bottom of the pool.

If you already have a picture of the place you want to build, you can give it to Codex as a reference. To try it with this pool, use the ChatGPT desktop app to [take an Appshot](https://developers.openai.com/codex/appshots) with these images in view.

I kept asking Astra to push the level of detail in the models and the quality of the textures and materials. Once I could walk around the pool, I could point out exactly what bothered me. Here are a few of my follow-up prompts, combined.

You can see why I kept asking about the yard. From this corner of the pool it occupies a tiny part of the picture. Walk up to the hole in the wall and it’s most of the picture.

### How long did it take?

I went back through the conversation. Astra sent me a link to the playable workshop 28 minutes after my first prompt in Persistent mode. I asked for the pool, and before the first hour was up, Astra was already testing it at 4K.

From there, a lot of my prompts came from playing. Less than an hour and a half into the project, I was sending Astra a screenshot of some strange squares on a wet floor. I could keep exploring while it worked on a fix, then go back to the same spot and see what had changed.

These days, the longest waits are for my Mac to bake the lighting on the CPU or render frames for a 4K video on the GPU. Once those jobs are running, the calculations themselves don’t use model tokens. One of the later lighting bakes for the original pool took about 41 minutes. I’d had a whole room to walk around in 28.

## Building the lighting engine

One of the nice things about setting the whole game at golden hour is that the sun never has to move. A patch of sunlight on the floor illuminates the wall the same way whether I’m standing on the deck or down in the pool. But the reflection of a window in a puddle changes with every step.

Usually I’d pick an engine first and see how close I could get with the lighting tools it gave me. Here I could describe those two effects to Astra, ask it to build the global illumination system, and leave the choice of tools to it.

Astra came up with a hybrid approach. It could calculate the diffuse light bouncing around the building ahead of time, leaving the browser more time each frame for things like the reflection in the puddle.

As with [Void Explorer](https://developers.openai.com/blog/how-to-build-games-with-astra), Astra chose Three.js. It manages the meshes and cameras and draws the scene with [WebGL 2](https://developer.mozilla.org/en-US/docs/Web/API/WebGL_API). It also lets you supply your own shaders and [render a view into a texture](https://threejs.org/manual/pages/rendertargets.html). We used that last feature to draw reflections in the water.

Astra wrote the code that models the pool, a C++ path tracer to calculate how light travels through it, and the [GLSL shaders](https://developer.mozilla.org/en-US/docs/Games/Techniques/3D_on_the_web/GLSL_Shaders) that use those calculations to light the scene in the browser. It used [Vite](https://vite.dev/guide/) to build the app, [sharp](https://sharp.pixelplumbing.com/) to prepare the textures, and [Playwright](https://playwright.dev/) to inspect the running game.

### Tracing daylight back to the opening

To see how Astra calculated the bounced light, go back to the graffiti on the wall. The path tracer runs on the CPU and uses the building’s geometry and a simplified version of its materials.

The tracer works backward from a point on the graffiti, sending rays out into the room. When one hits the floor, it checks whether sunlight can reach that spot through the hole in the wall. If it can, the angle of the sunlight and the color of the floor both affect how much red, green, and blue light bounces back onto the graffiti.

The tracer also follows paths that bounce off several surfaces. It saves the results in textures called [lightmaps](https://docs.godotengine.org/en/stable/tutorials/3d/global_illumination/using_lightmap_gi.html) that cover the walls, floors, and other surfaces. In the original pool, it averages 768 samples per lightmap pixel, with up to five bounces per path. Computing and storing the light ahead of time is called *baking*. There’s also a grid of [light probes](https://docs.unity3d.com/Manual/LightProbes.html) through the rooms for objects that don’t have their own map.

The tracer stores light that comes straight from the sky separately from light that has bounced around the room. That’s what lets us switch the bounced light off and see what it adds.

Bounced light off. Direct sunlight and skylight are still on.

Bounced light on, with the camera and exposure held fixed.

Look at the depth marker on the right. You can make out the green of the tiles around it and the graffiti below it. The patches of direct sun on the other side of the pool are in exactly the same places.

The browser downloads the baked lighting with the game. It also renders the original hall once from the sun’s point of view to record what blocks the sunlight. As you walk, the shaders consult that [shadow map](https://learn.microsoft.com/en-us/windows/win32/dxtecharts/common-techniques-to-improve-shadow-depth-maps#shadow-depth-maps-review) to work out where the sun hits, look up the baked light, and calculate the highlights and reflections for your current view. You can turn around and see the other side of the room without tracing all those bounces again.

The tradeoff showed up when we cut a new doorway in the filtration room. We had to bake the daylight again to account for the opening. Changing the angle of the sun would mean doing that too. If I wanted a day and night cycle or walls you could knock down, I’d put that in the first prompt. It would change how much of the lighting Astra could compute ahead of time.

### Making the lighting respond to a moving flashlight

The sun stayed put. The flashlight had to move with me. When I asked Astra for one, I wanted to see the dust in the beam and the light bouncing off whatever I pointed it at.

Astra used a second view, this time from the flashlight, to sample the surfaces in its beam. Each lit patch acts like a small light source. The engine estimates how much light those patches send back into the room, checks for walls in the way, and updates a small grid of light samples near the beam. It’s an approximation of one bounce that runs on the GPU. Aim at a colored wall and even surfaces just outside the beam can pick up some of that color.

In the first test, the air lit up so brightly that it hid the wall. Astra reduced the amount of [light scattered by the air](https://www.pbr-book.org/4ed/Volume_Scattering/Volume_Scattering_Processes) until you could see both the dust and the joints between the tiles. You can try it with F.

### Prompting Astra for photorealistic materials

What gave away the wall texture was a patch of damaged plaster. I could stand at one end of the pool and see that exact patch repeated all the way down the hall.

I like what Astra did when I asked for more variation. It used the building itself to decide where the wear would show up. Look under the windows and you’ll see streaks where rainwater ran down the wall. There are rust stains below the metal fittings and whole patches of tiles missing along the old waterline.

Then I walked down into the basin.

The quality setting I was using capped the image at 2.35 million pixels. A 3840 × 2160 frame has about 8.3 million. Astra added a native resolution setting and put the actual pixel dimensions in the menu. I could see at a glance what resolution I was actually playing at.

The funny thing about asking for glossy tiles is that Astra specifically asked for *no shine* when it generated the texture. Here’s part of its image generation prompt for the ivory ceramic.

The image gave us the color of the glaze, down to the hairline cracks and yellow water stains. Astra wrote a shader to lay out the tiles, recess the grout, and vary the roughness of the surface. That way the engine could work out where the shine belonged as I moved.

Looking down from inside the basin. The black lane marking is still visible
through the broken tiles and standing water.

Try walking sideways while looking down. On intact glaze, the reflection of a window moves with you. It breaks up at the chipped edges and grout, then becomes much sharper where water has collected. A highlight painted into the texture would stay in the same place.

Look straight down at a glazed tile and you can see its color through the glaze. Look along the floor toward the windows and their reflection can almost hide the color. The shallower the angle, the more light the glaze reflects. That’s the [Fresnel effect](https://dev.epicgames.com/documentation/en-us/unreal-engine/using-fresnel-in-your-unreal-engine-materials).

**Roughness** changes how sharp that reflection is. On a smooth tile you might make out the bars of a window. A scuffed patch scatters the reflected light in more directions, blurring the bars. At a chipped edge, the surface tilts, so it reflects a different part of the room.

This is an example of [physically based rendering](https://dev.epicgames.com/documentation/en-us/unreal-engine/physically-based-materials-in-unreal-engine). Astra’s shader uses the color, roughness, and orientation of the surface at each point to work out how it reflects light. You can change the finish of a tile without changing the image that gives it its color.

Here too, Astra combined two techniques. For the tiles on the walls, it stored views of the room at several points. The shader uses these [reflection probes](https://docs.godotengine.org/en/stable/tutorials/3d/global_illumination/reflection_probes.html) to approximate what you’d see in the glaze from different angles. For a puddle on the floor, the engine draws a [planar reflection](https://dev.epicgames.com/documentation/en-us/unreal-engine/planar-reflections-in-unreal-engine) by rendering a fresh view from a mirrored camera as you move.

As for my request for a hundred times more rubble, Astra built a generator for 2.4 million small fragments around the larger piles. The renderer skips pieces hidden in other rooms or too small to see from where you’re standing. Only the larger fragments contribute individually to the shadows and the lighting bake. That lets me see individual tile chips underfoot without drawing them from the other end of the hall.

### Sending a screenshot and describing how I moved

I sent Astra a screenshot of some strange squares in the light on a wet floor. It found the radiator in the picture and reproduced the view.

Before. Parts of the reflection disappear in squares.

After lowering the concrete beneath the floor.

The top of the concrete foundation was at exactly the same height as the finished floor. The renderer couldn’t consistently decide which surface was in front, a problem called [z-fighting](https://docs.godotengine.org/en/stable/tutorials/3d/3d_rendering_limitations.html#depth-buffer-precision). Astra lowered the foundation and checked the reflection again from three positions. I’d described it as a lighting problem.

Another screenshot came with a single observation.

You couldn’t see the blink in the screenshot. The picture told Astra which doorway I meant, and *in and out* told it how to reproduce it. The exposure was steady. The engine was changing which parts of the neighboring room and which shafts of light it drew as I crossed the threshold.

Astra wrote a browser test that puts the camera on either side of the threshold, ten micrometers apart, and compares the frames with motion and grain turned off. The views should be almost identical. The test repeats the comparison facing the other way.

One of the fixes was to change what the engine considers visible through a door. To draw the reflection on a wet floor, it looks at the scene from a virtual camera *below* the floor. From there, part of the view into the next room passes below the threshold. Astra extended the opening downward for that visibility check. It also changed how the engine calculates the distance a ray travels through the haze in each room.

We kept that test. It caught the same kind of flicker in rooms we built later. If you send Astra a screenshot of a problem like this, I’d include where you were walking and which way you were looking. Then ask it to save the view and repeat the same movement after the fix.

## Designing a second pool that still feels open

I’d spent so much time asking Astra to chip the tiles and cover the floor in rubble that I started wondering how the same lighting would look in a pool that was still open. I wanted the showers running and toys drifting in the water, as if everyone had disappeared a few seconds ago.

Astra wrote out the walk, room by room. It suggested a passage behind the old filtration tanks. The farther you went, the cleaner the building would get. You’d hear water running through the pipes long before you saw the pool.

I liked that idea. When I asked Astra to go ahead and build it, I added, “I want the water, the pool toys and the lighting to be insanely photorealistic.” Astra divided the work on the rooms, water, toys, lighting, and sound among subagents.

The way into the second pool, behind the filtration tanks.

In the game, you can follow the sign for Bassin n° 2 behind the tanks. You hear running water as the plaster gives way to clean tiles. You walk through the changing room, past a running shower, and through a shallow footbath. On the other side of the doors, the pool is full of water and inflatable toys. There’s nobody there.

Bassin n° 2. You can take the stairs on the right down to a dry gallery and
look into the pool from below the waterline.

The toys gave us another reason to combine baked and dynamic lighting. As a float drifts across the pool, its shadow has to move with it. Astra added a separate shadow map for moving objects and kept the baked light for the room.

Walking between the two wings turned up a problem with the flashlight. Its bounced light passed straight through partitions in the new wing because the code still only checked for walls in the old one. Astra extended that check to both wings.

On a recording of that same walk, my footsteps were loud enough to drown out the machinery in places. Astra listened to it and adjusted the mix.

You can feel those footsteps too. Each time your foot lands, the camera gives a little jolt. The game times both the sound and the jolt by measuring how far you actually moved after checking for collisions. Walk into a wall and hold the forward key, and you stop taking steps. After a run, the rise and fall of the camera slows as you catch your breath.

The game synthesizes the sound in the browser with the [Web Audio API](https://developer.mozilla.org/en-US/docs/Web/API/Web_Audio_API). You hear machinery through the opening that leads to it, and the echo changes as you move between rooms. An occasional crack or a splash behind you gives you a reason to stop and look back. There’s still nothing chasing you.

### Using one drawing for the skylight and the light it casts

In the first pool, I’d been watching the sun come through broken windows. While Astra was working on the second, I wondered what that same light would look like coming through stained glass.

Bassin des Iris, at the end of a turning passage off the paddling pool.

Astra drew the skylight in code, with eight irises around a central flower and a dragonfly in each corner. The same image gives the glass its color, filters the light in the bake, and projects the pattern onto the marble in the running game. The sunbeam is deliberately redirected in this room to put the pattern where we wanted it.

Looking down at the reflection of the skylight. You can also see the mosaic
on the bottom of the pool through the water.

This is what I like about having access to the engine. We could work on the drawing, the geometry of the frame holding the glass, and the way light passes through it in the same conversation. You can [start in the marble bath](https://afterlight-piscine-des-ormes.openai.chatgpt.site/?start=iris) and look from the glass to the columns and down into the water.

If you play on a compatible display and browser, Afterlight can use WebGPU to [display the highlights in HDR](https://developer.chrome.com/blog/new-in-webgpu-129). The images here are in standard dynamic range.

Sunlight glinting off the water can be many times brighter than a white tile beside it. Afterlight keeps that range of brightness in its calculations even if you’re playing on a standard display.

The engine then maps those values to the range your screen can show. That’s called [tone mapping](https://dev.epicgames.com/documentation/en-us/unreal-engine/color-grading-and-the-filmic-tonemapper-in-unreal-engine). On a standard display, it squeezes the brightest values closer together. With HDR output, the glint can get much brighter while the white tile stays about the same.

You can see the camera adjust its [exposure](https://dev.epicgames.com/documentation/en-us/unreal-engine/auto-exposure-in-unreal-engine) on either display. Face the bright windows and the image darkens quickly. Turn back into the room and it brightens more slowly. That’s why we held exposure fixed in the two screenshots of bounced light. Otherwise the camera could brighten the darker view and hide some of the difference.

## What you can try today

If you want to try building your own 3D engine, here’s a prompt you can adapt. I shared a version of it after building Afterlight.

Pick a place you’d like to explore and tell Astra what you want to be able to do there. Ask for a version you can play early. Walking around that first room gave me more ideas than I could have put in the prompt.

I’d still like to walk into that pool at sunrise and watch the light move across the tiles over the course of the day. And every time I look through the hole in the wall, I want to keep walking. Could I get GPT-6.3 Astra to build a whole neighborhood with as much detail as we put into that one room? Maybe I’ll try that next.

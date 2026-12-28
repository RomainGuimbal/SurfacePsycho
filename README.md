# SurfacePsycho

*SurfacePsycho is a Blender add-on for designers. It is actively developed since May 2023.*


## Concept
![Surface Psycho simply explained](https://github.com/RomainGuimbal/SurfacePsycho/assets/39882829/1c2f17b8-cf11-4e87-af30-346958bcf929)

## Key Features

> [!WARNING]
> The add-on is still in Alpha. Expect Instabilities, breaking changes and modifiers incompatibilities when mixing versions.

### Model with NURBS
Through a growing set of GeometryNodes modifiers, SurfacePsycho allows true **non-destructive** NURBS modeling with real time editing ! You can trim, project, interpolate, and connect surfaces and curves with continuity control.

>  [!IMPORTANT]
> Anything you make with SP is strictly Blender-vanilla and the add-on is not necessary to share or re-open your files (the add-on is only needed for I/O and better UX)

### Export to CAD
Share your creation with your local polygon-allergic engineering department by exporting proper .STEP
In addition you can export any 2D shape as .SVG for a complete integration of the design process.

### Import CAD file
SurfacePsycho is close to able to do complete STEP/IGES import, and for the first time ever in any software I know, importing a .STEP gives you direct editing access to the shapes : No more dead surfaces !



## Contribute
### Setup
   1. Fork the repository
   2. Clone your fork on your machine *
   3. Install [*Move yo' Node*](https://github.com/RomainGuimbal/MoveYoNode/releases) add-on ("MYN"). This is an add-on to manage the nodes
   4. Configure MYN user preferences
      - Working folder : where you have the blend files you are making the nodes in
      - Lib path : ``your_surfacepsycho_fork/SP NodeLib.blend``
   5. MYN panel is in the right menu of the node editor
### Make a node
   1. Import all existing node groups by using ``Import Lib`` in MYN panel 
   2. Ready to node !
   3. Mark your node as asset if it is an end-user feature. On the asset, fill the "Author" field. If your node is made using an LLM, please note the name of the LLM model instead

### Publish it
   1. Once your node is ready, select it and use ``Push to Lib``. If your node is a modifier, from the modifier stack search the operator `MYN - Push Node Group to Lib` (``F3`` for operator serach)
   2. Commit the changes to github *
   3. Do a pull request from your fork toward origin/main (In the pull request, specify the name of the node and its usage)
   4. If there is a merge conflict, sync your your git fork first, then ``Push to Lib`` again and update your pull request **

   > *If you are not familiar with git, use [GitHub Desktop](https://docs.github.com/en/desktop/installing-and-authenticating-to-github-desktop/installing-github-desktop) and search the 

   > **To remove conflict issues, the lib file will be eventually replaced by nodebpy files. However there is still some work before this can be seamless

### Edit a node
   1. Link the node you want to edit (or use ``Import Lib`` for simplicity)
   2. Make it local
   3. Edit
   4. ``Push to Lib``
   
   > Alternatively, for simple changes, you can directly edit the lib file 


---
## [Documentation](https://romainguimbal.github.io/surface-psycho/documentation/)

## [News](https://blenderartists.org/t/surfacepsycho-addon-project/1487629)

## [Discord](https://discord.gg/mzTmXUUwS)

## [🌀 **GREAT DONATION PORTAL** 🌀](https://romainguimbal.github.io/sp-donation/sp-donation.html)

# Install and Setup

## Install
In ``Edit > Preferences > Get Extentions`` Search for "Surface Psycho" and click ``Install``.

## Setup

### Asset library

Auto installed with the add-on. You should see a new library in the asset browser.


![Asset-lib](Images/asset-lib.jpg)


 Assets location :
- Windows : `%APPDATA%\SurfacePsycho\Assets`
- macOS : `~/Library/Application Support/SurfacePsycho/Assets`
- Linux : `~/.config/surfacepsycho/assets`

<!--  TO CONFIRM
> In the preferences, you can pick another directory and modify the assets Note the will no longer be updated with the add-on. -->

## Matcaps
To register SP matcaps go to `Preferences > Add-ons > SurfacePsycho > Psycho Matcaps` and click `Add`

![alt text](Images/add-matcaps.jpg)

## Troubleshoot
If you encounter any issue not described below, please [report it ↗️](https://github.com/RomainGuimbal/SurfacePsycho/issues).
### "DLL not found"
In some still unclear configurations, the add-on fails to load with an error "DLL not found". To fix it go to your extension folder
`...\Blender Foundation\Blender\X.X\extensions` and delete `.cache` and `.local` folders. This will force to reinstall the external python modules.
> If you encounter any issue with this procedure, please let me know.
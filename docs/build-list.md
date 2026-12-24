<!-- Written by scripts/catalogue.py from data/. Edit the data, not this page. -->

# What openclone should do

Each list runs from the most worth doing to the least. The score is pain x (6 - effort), plus 5 if someone asked for it. Pain and effort are judgements from 1 to 5.

## Start here

1. **Cleaning up AI-generated 3D models (Magics, Netfabb, Quad Remesher)** (help). Asked for, and nearly there. Meshwright already repairs, rebuilds, unwraps and re-textures. It has no smoothing step and no Mac version. On our Mac it all ran except rebuilding in quads, which needs one library compiled.
2. **Expensify** (build). A clear job, and a fair test of building with AI. TaxHacker reads receipts under the MIT licence, but it is made for one person. Teams, reports, approval and paying people back all have to be added.

## Build

Nothing open does the whole job. Start from the project named, if there is one.

| Paid tool | Score | Pain | Effort | Start from | Note |
| --- | --- | --- | --- | --- | --- |
| **QuickBooks and Xero** | 10 | 5 | 4 |  | The bookkeeping exists. Bank feeds and each country's tax filing do not. |
| **Expensify** | 9 | 3 | 3 | [TaxHacker](https://github.com/vas3k/TaxHacker) | Reading a receipt is solved. Teams, approval and paying people back are not. |
| **Lumion, Enscape and Twinmotion** | 9 | 3 | 3 |  | Blender renders buildings well. One-click scenes from a building model are missing. |
| **Mindbody and Fresha** | 9 | 3 | 3 |  | Booking exists. Memberships, payments and staff schedules do not. |
| **Strava** | 9 | 3 | 3 |  | Endurain and FitTrackee keep and share your activities. You record them with another app. |
| **Descript** | 9 | 3 | 3 | [CutScript](https://github.com/DataAnts-AI/CutScript) (quiet, new) | Rescript does it and forbids business use. |
| **AppFolio and Buildium** | 9 | 3 | 3 |  | Rent and leases are partly covered. Accounts, repairs and tenant screening are not. |
| **GraphPad Prism and OriginPro** | 9 | 3 | 3 |  | Guided tests with publication-ready graphs in one app. |
| **Articulate 360** | 9 | 3 | 3 |  | Quizzes and pages exist. Free-form slides with triggers do not. |
| **Zscaler and Cloudflare Access** | 8 | 4 | 4 |  | Private access to your own apps is covered. Filtering all web traffic is not. |
| **monday.com** | 8 | 4 | 4 |  | The flexible board that anyone can reshape is missing. |
| **Fivetran** | 8 | 4 | 4 |  | Moving the data works. Hundreds of maintained connectors are the hard part. |
| **Google Maps Platform and Mapbox** | 8 | 4 | 4 |  | Maps, routes and search exist separately. Traffic and place data do not. |
| **Citrix** | 8 | 4 | 4 |  | Reaching one machine from a browser works. Publishing Windows apps to many people does not. |
| **Readwise Reader** | 8 | 2 | 2 |  | Highlights, spaced review and one inbox for everything you read. |
| **Synthesia and HeyGen** | 6 | 3 | 4 |  | The best-known project limits what you may do with it. |
| **DeepL Pro** | 6 | 3 | 4 |  | Translation quality is the gap. |
| **Benchling** | 6 | 3 | 4 |  | Notebooks are covered. Sequence design inside them is not. |
| **Clio** | 6 | 3 | 4 |  | Files, deadlines and letters exist. It is made for German law firms. |
| **StreamYard** | 6 | 2 | 3 |  | Bringing guests into a browser studio works. Streaming to several sites from it does not. |
| **RizomUV** | 6 | 2 | 3 |  | Unwrapping exists. Fast, tidy packing for artists is behind. |
| **SnapGene** | 6 | 2 | 3 |  | Planning a cloning step works. One polished plasmid editor is missing. |
| **HubSpot** | 5 | 5 | 5 |  | Marketing and sales exist separately. Nothing joins them cleanly. |
| **TurboTax** | 5 | 5 | 5 |  | Every country is its own product, updated every year. |
| **BrowserStack** | 4 | 4 | 5 |  | Browsers are covered. Real phones need hardware. |
| **CrowdStrike Falcon** | 4 | 4 | 5 |  | Wazuh watches and reports. Stopping an attack on its own is behind. |
| **Gusto and ADP** | 4 | 4 | 5 |  | Payroll rules differ in every country and must be kept current. |
| **MATLAB and Simulink** | 4 | 4 | 5 |  | Octave runs much MATLAB code. Simulink and the toolboxes are the gap. |
| **Coda** | 4 | 2 | 4 |  | Documents and tables exist separately, not as one tool. |
| **iZotope RX** | 4 | 2 | 4 |  | Repairing damaged recordings has no clean tool. |
| **Kontakt** | 4 | 2 | 4 |  | Good samplers exist. None opens the libraries people already own. |
| **Marmoset Toolbag** | 4 | 1 | 2 |  | Baking exists. Quick, good-looking presentation renders in one app do not. |
| **Norton and Malwarebytes** | 3 | 3 | 5 |  | Finding known viruses works. Keeping up with new ones takes a lab. |
| **ETABS and STAAD.Pro** | 3 | 3 | 5 |  | The maths exists. Building codes and a friendly app do not. |
| **TIA Portal and CODESYS** | 3 | 3 | 5 |  | They program their own controllers, not Siemens or Rockwell ones. |
| **SpeedTree** | 3 | 1 | 3 |  | Growing a tree works. Wind and game-ready detail levels are missing. |
| **Mastercam** | 2 | 2 | 5 |  | Simple milling works in FreeCAD. Five-axis work and proven machine output are missing. |
| **Houdini** | 2 | 2 | 5 |  | Blender's node system covers a small part of it. |

## Fork

The best project is open except for paid parts. Take the open part, and build the rest.

| Paid tool | Score | Pain | Effort | Start from | Note |
| --- | --- | --- | --- | --- | --- |
| **Zapier and Make** | 15 | 5 | 3 | [Activepieces](https://github.com/activepieces/activepieces) (paid parts) | Node-RED is open throughout but made for technical people. Activepieces is easy, with paid parts. |
| **NinjaOne** | 9 | 3 | 3 | [Breeze](https://github.com/LanternOps/breeze) (paid parts, new) | Breeze is close, but parts of it need a paid licence. Tactical RMM isn't under an open source one. |
| **Pendo and Appcues** | 9 | 3 | 3 | [Usertour](https://github.com/usertour/usertour) (paid parts) | Usertour does tours and checklists. Some features need a paid licence. |
| **Jamf and Intune** | 8 | 4 | 4 | [Fleet](https://github.com/fleetdm/fleet) (paid parts) | Fleet manages Macs, Windows and phones. Several features need a paid licence. |
| **Courier** | 6 | 2 | 3 | [Novu](https://github.com/novuhq/novu) (paid parts) | Novu sends through every channel. Some features need a paid licence. |
| **ShipStation** | 6 | 2 | 3 | [Karrio](https://github.com/karrioapi/karrio) (paid parts, stopped) | Karrio was paused by its owners in 2026. |

## Maintain

The software is good and open, and its owners have stopped or slowed down.

| Paid tool | Score | Pain | Effort | Start from | Note |
| --- | --- | --- | --- | --- | --- |
| **KnowBe4** | 12 | 3 | 2 | [Gophish](https://github.com/gophish/gophish) (stopped) | Sending the test emails works. Training courses are missing. |
| **Carta** | 9 | 3 | 3 | [Captable](https://github.com/captableinc/captable) (stopped) | Captable is archived. Its last change was in September 2024. |
| **UiPath and Power Automate** | 8 | 4 | 4 | [OpenRPA](https://github.com/open-rpa/openrpa) (quiet) | OpenRPA has slowed down. OpenAdapt records what you do and replays it. |
| **Character Creator** | 4 | 2 | 4 | [MakeHuman](https://github.com/makehumancommunity/makehuman) (stopped) |  |

## Help

Someone is already building it in the open. Test it, fix what fails, and send the fixes back. A second version would split the work.

| Paid tool | Score | Pain | Effort | Start from | Note |
| --- | --- | --- | --- | --- | --- |
| **Cleaning up AI-generated 3D models (Magics, Netfabb, Quad Remesher)** | 21 | 4 | 2 | [Meshwright Studio](https://github.com/GeekatplayStudio/Meshwright) (new) | Meshwright repairs, rebuilds, unwraps and re-textures in one app. It is made for Windows and has no smoothing step. |
| **Adobe Substance 3D Painter** | 17 | 4 | 3 | [TextureCraft](https://github.com/storytold/texturecraft) (new) | ArmorPaint is the finished one. TextureCraft works most like Painter and is a few months old. |
| **Adobe Acrobat Pro** | 15 | 5 | 3 | [KillerPDF](https://github.com/SteveTheKiller/KillerPDF) (new) | KillerPDF edits the text in a PDF but has no Mac version. PdfCraft has one and calls itself alpha. |
| **Canva Pro** | 15 | 5 | 3 | [Canvix](https://github.com/mir-ashiq/canvix) (new) | Three young projects do this. None has the template library people pay Canva for. |
| **CapCut Pro** | 12 | 4 | 3 | [OpenReel Video](https://github.com/Augani/openreel-video) (new) | OpenReel does captions and recording. OpenCut is being rewritten. Phone apps are missing. |
| **JFrog Artifactory** | 12 | 4 | 3 | [Artifact Keeper](https://github.com/artifact-keeper/artifact-keeper) (new) |  |
| **Grammarly** | 12 | 4 | 3 | [GemType](https://github.com/riponcm/GemType) (new) | GemType works everywhere you type and sends the text to Google. Meboki keeps it on your Mac. |
| **Meshy, Tripo and Rodin** | 12 | 3 | 2 | [Modly](https://github.com/lightningpixel/modly) (new) | Runs on your own graphics card. Each model has its own licence. |
| **Camtasia** | 12 | 3 | 2 | [OpenReel Video](https://github.com/Augani/openreel-video) (new) |  |
| **Greenhouse and Lever** | 12 | 3 | 2 | [OpenATS](https://github.com/chamals3n4/OpenATS) (new) | OpenATS covers the whole hiring flow. It is a small project under a year old. |
| **Miro** | 10 | 5 | 4 | [HyCanvas](https://github.com/hyscaler/HyCanvas) (new) | HyCanvas has sticky notes, a timer and voting, and is a few months old. |
| **AutoCAD** | 10 | 5 | 4 | [Open CAD Studio](https://github.com/HakanSeven12/OpenCADStudio) (new) | Open CAD Studio reads and writes DWG. It is less than a year old. |
| **CleanMyMac** | 10 | 2 | 1 | [PureMac](https://github.com/momenbasel/PureMac) (new) |  |
| **ElevenLabs** | 9 | 3 | 3 | [VoiceStudio](https://github.com/debpalash/VoiceStudio) (new) |  |
| **Microsoft OneNote** | 9 | 3 | 3 | [NoteCraft](https://github.com/AlienTechSoftware/notecraft) (new) | NoteCraft aims at all of it and calls itself alpha. |
| **Gong** | 9 | 3 | 3 | [Playcall](https://github.com/Dphenomenal101/playcall) (new) | Playcall scores uploaded calls. It is one person's young project. |
| **SketchUp Pro** | 9 | 3 | 3 | [IngeTrazo](https://github.com/ingelibre/ingetrazo) (new) | IngeTrazo opens SketchUp files. It is a few months old. |
| **Bluebeam Revu** | 9 | 3 | 3 | [Open PDF Studio](https://github.com/OpenAEC-Foundation/open-pdf-studio) (new) |  |
| **Semrush and Ahrefs** | 8 | 4 | 4 | [OpenSEO](https://github.com/every-app/open-seo) (new) | The app is open. The search data behind it is still bought from a provider. |
| **Duolingo Max** | 6 | 3 | 4 | [FreeLingo](https://github.com/artcc/freelingo) (new) | FreeLingo writes its lessons with AI. Nobody has checked how well they teach. |
| **ZBrush** | 6 | 3 | 4 | [OxyBrush](https://github.com/crisprintsstuff/OxyBrush) (new) | Very dense models and automatic retopology are behind. |
| **Discord Nitro** | 6 | 3 | 4 | [Fluxer](https://github.com/fluxerapp/fluxer) (new) |  |
| **Procreate** | 6 | 3 | 4 | [Capy Canvas](https://github.com/capyatelier/capycanvas) (new) | Capy Canvas runs on the iPad and is a few months old. |
| **Toast** | 6 | 3 | 4 | [FloCafe](https://github.com/FreeOpenSourcePOS/FloCafe) (new) | FloCafe does orders and kitchen screens. Card terminals are missing. |
| **Life360** | 6 | 2 | 3 | [Paralino](https://github.com/paralino/paralino) (new) |  |
| **Riverside** | 6 | 2 | 3 | [Tapry](https://github.com/tapry/tapry) (new) | Tapry records each guest on their own machine. One person has built it in weeks. |
| **Cricut Design Space and Silhouette Studio** | 6 | 2 | 3 | [StencilCraft](https://github.com/storytold/stencilcraft) (new) |  |
| **Bartender** | 5 | 1 | 1 | [Thaw](https://github.com/thaw-app/Thaw) (new) |  |
| **Revit** | 4 | 4 | 5 | [BIMCraft](https://github.com/IPedrax/BIMCraft) (new) |  |
| **Adobe After Effects** | 4 | 4 | 5 | [EffectCraft](https://github.com/storytold/effectcraft) (new) |  |
| **Ableton Live** | 4 | 4 | 5 | [Nota](https://github.com/nota-daw/nota) (new) | Nota launches clips and scenes. It is a few months old. |
| **Marvelous Designer and CLO** | 4 | 2 | 4 | [FashionCraft](https://github.com/opopina/fashioncraft) (new) |  |
| **TripIt Pro** | 4 | 1 | 2 | [TREK](https://github.com/liketrek/TREK) (new) |  |
| **QLab** | 4 | 1 | 2 | [Inkue](https://github.com/FonograF/Inkue) (new) |  |
| **Parallels Desktop** | 3 | 3 | 5 | [BoxCraft](https://github.com/storytold/boxcraft) (new) | Fast 3D graphics in Windows is the gap. |
| **Procore** | 3 | 3 | 5 | [OpenConstructionERP](https://github.com/datadrivenconstruction/OpenConstructionERP) (new) | It has drawings, defects and a site diary. It is less than a year old. |
| **Ansys, Abaqus and COMSOL** | 3 | 3 | 5 | [FieldCraft](https://github.com/tangency-labs/fieldcraft) (new) |  |
| **Rhino** | 2 | 2 | 5 | [Serpentine3D](https://github.com/chisomobanzi/Serpentine3D) (new) |  |

## Open projects short of people

Open throughout and useful to a tool in the catalogue, but archived, or with fewer than 12 commits in the last year on any branch. Some are simply finished. Ask the owners before taking anything over.

| Project | Last commit | Commits in a year | Archived | Stars | Useful for |
| --- | --- | --- | --- | --- | --- |
| [Ice](https://github.com/jordanbaird/Ice) | 2025-09-20 | 0 |  | 30,279 | Bartender |
| [Chatterbox](https://github.com/resemble-ai/chatterbox) | 2026-11-04 | 10 |  | 29,193 | ElevenLabs |
| [Video2X](https://github.com/k4yt3x/video2x) | 2026-03-07 | 4 |  | 23,259 | Topaz Video |
| [Hammerspoon](https://github.com/Hammerspoon/hammerspoon) | 2026-11-22 | 11 |  | 16,606 | Keyboard Maestro and BetterTouchTool |
| [APITable](https://github.com/apitable/apitable) | 2026-09-06 | 6 |  | 15,694 | Notion, Coda, Airtable, monday.com |
| [Gophish](https://github.com/gophish/gophish) | 2024-09-23 | 0 |  | 14,528 | KnowBe4 |
| [TRELLIS.2](https://github.com/microsoft/TRELLIS.2) | 2026-06-05 | 5 |  | 13,927 | Meshy, Tripo and Rodin |
| [FerretDB](https://github.com/FerretDB/FerretDB) | 2026-02-07 | 2 |  | 11,119 | MongoDB Atlas |
| [Olive](https://github.com/olive-editor/olive) | 2024-12-05 | 0 |  | 9,175 | Adobe Premiere Pro |
| [Instant Meshes](https://github.com/wjakob/instant-meshes) | 2019-11-03 | 0 |  | 6,365 | Cleaning up AI-generated 3D models (Magics, Netfabb, Quad Remesher) |
| [DeepFilterNet](https://github.com/Rikorose/DeepFilterNet) | 2026-11-06 | 1 |  | 5,280 | iZotope RX |
| [Frappe Books](https://github.com/frappe/books) | 2026-10-02 | 118 | yes | 5,018 | QuickBooks and Xero |
| [7-Zip](https://github.com/ip7z/7zip) | 2026-11-07 | 10 |  | 4,878 | WinRAR |
| [Direct File](https://github.com/IRS-Public/direct-file) | 2026-06-11 | 1 |  | 4,803 | TurboTax |
| [Ueli](https://github.com/oliverschwendener/ueli) | 2026-12-03 | 119 | yes | 4,616 | Raycast Pro and Alfred |
| [OpenRPA](https://github.com/open-rpa/openrpa) | 2026-12-15 | 6 |  | 3,147 | UiPath and Power Automate |
| [MicroMDM](https://github.com/micromdm/micromdm) | 2026-11-16 | 2 |  | 2,718 | Jamf and Intune |
| [xatlas](https://github.com/jpcy/xatlas) | 2022-07-25 | 0 |  | 2,668 | Cleaning up AI-generated 3D models (Magics, Netfabb, Quad Remesher), RizomUV |
| [LibreLingo](https://github.com/kantord/LibreLingo) | 2026-06-19 | 2 | yes | 2,631 | Duolingo Max |
| [Vital](https://github.com/mtytel/vital) | 2022-04-20 | 0 |  | 2,275 | Serum |
| [audapolis](https://github.com/bugbakery/audapolis) | 2026-06-24 | 2 |  | 1,915 | Descript |
| [MakeHuman](https://github.com/makehumancommunity/makehuman) | 2024-06-26 | 0 |  | 1,724 | Character Creator |
| [Klaro](https://github.com/kiprotect/klaro) | 2025-03-27 | 0 |  | 1,537 | Cookiebot |
| [QRemeshify](https://github.com/ksami/QRemeshify) | 2024-10-08 | 0 |  | 1,318 | Cleaning up AI-generated 3D models (Magics, Netfabb, Quad Remesher) |
| [PyMeshLab](https://github.com/cnr-isti-vclab/PyMeshLab) | 2026-02-03 | 8 |  | 1,023 | Cleaning up AI-generated 3D models (Magics, Netfabb, Quad Remesher) |
| [QuadriFlow](https://github.com/hjwdzh/QuadriFlow) | 2019-12-07 | 0 |  | 914 | Cleaning up AI-generated 3D models (Magics, Netfabb, Quad Remesher) |
| [Captable](https://github.com/captableinc/captable) | 2024-09-19 | 0 | yes | 827 | Carta |
| [Adapt Authoring](https://github.com/adaptlearning/adapt_authoring) | 2026-08-04 | 2 |  | 564 | Articulate 360 |
| [Trelby](https://github.com/trelby/trelby) | 2025-10-21 | 0 |  | 359 | Final Draft |
| [CutScript](https://github.com/DataAnts-AI/CutScript) | 2026-03-06 | 11 |  | 283 | Descript |
| [Taguette](https://github.com/remram44/taguette) | 2026-12-16 | 10 |  | 94 | NVivo and MAXQDA |
| [Ennuicastr](https://github.com/ennuicastr/ennuicastr) | 2026-08-06 | 3 |  | 83 | Riverside |

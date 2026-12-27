<!-- Written by scripts/catalogue.py from data/. Edit the data, not this page. -->

# Paid tools and their open alternatives

873 paid tools, checked against 1751 open projects.

| Status | Tools | Meaning |
| --- | --- | --- |
| Exists | 527 | An open project does the job and is at least a year old |
| Exists, falls short | 14 | An open project covers the job, but something people pay for is missing or worse |
| New, unproven | 113 | An open project does the job or aims to, but is new or unfinished |
| Exists, short of people | 17 | An open project does the job, but almost nobody works on it |
| Missing: paid parts only | 7 | The best project keeps some features for paying customers |
| Missing: partly covered | 185 | Open projects do some of the job |
| Missing | 10 | Nothing open found |

[method.md](method.md) explains how this is worked out and what nobody has tested.
[build-list.md](build-list.md) says what openclone should do about each gap.

Notes beside a project: *new* is under a year old, *quiet* had fewer than 12 commits in a year, *stopped* had none, *paid parts* and *not open source* are about the licence. An asterisk marks a Creative Commons licence: anyone may use, change and sell the work, but it isn't made for software. *Runs on* is about the project to try first.

## Office and documents

| Paid tool | Status | Try first | Licence | Runs on | Others | Note |
| --- | --- | --- | --- | --- | --- | --- |
| **Microsoft 365** | Exists | [ONLYOFFICE Docs](https://github.com/ONLYOFFICE/DocumentServer) | AGPL-3.0 | Mac, Windows, Linux, iOS, Android, Web browser | [LibreOffice](https://github.com/LibreOffice/core), [Collabora Online](https://github.com/CollaboraOnline/online), [CryptPad](https://github.com/cryptpad/cryptpad), [WordCraft](https://github.com/storytold/wordcraft) (new), [GridCraft](https://github.com/storytold/gridcraft) (new), [DeckCraft](https://github.com/storytold/deckcraft) (new), [GenOffice](https://github.com/genspark-ai/genoffice) (paid parts, new) |  |
| **Google Workspace** | Exists | [Nextcloud](https://github.com/nextcloud/server) | AGPL-3.0 | Mac, Windows, Linux, iOS, Android, Web browser | [La Suite Docs](https://github.com/suitenumerique/docs), [CryptPad](https://github.com/cryptpad/cryptpad), [Collabora Online](https://github.com/CollaboraOnline/online) |  |
| **Adobe Acrobat Pro** | New, unproven | [KillerPDF](https://github.com/SteveTheKiller/KillerPDF) (new) | GPL-3.0 | Windows, Linux, Android | [Stirling PDF](https://github.com/Stirling-Tools/Stirling-PDF) (paid parts), [PdfCraft](https://github.com/storytold/pdfcraft) (new), [BentoPDF](https://github.com/alam00000/bentopdf), [PDF Arranger](https://github.com/pdfarranger/pdfarranger), [Okular](https://github.com/KDE/okular), [Open PDF Studio](https://github.com/OpenAEC-Foundation/open-pdf-studio) (new) | KillerPDF edits the text in a PDF but has no Mac version. PdfCraft has one and calls itself alpha. |
| **DocuSign** | Exists | [DocuSeal](https://github.com/docusealco/docuseal) | AGPL-3.0 | iOS, Android, Web browser | [OpenSign](https://github.com/OpenSignLabs/OpenSign), [Documenso](https://github.com/documenso/documenso) (paid parts), [LibreSign](https://github.com/LibreSign/libresign) |  |
| **Typeform** | Exists | [HeyForm](https://github.com/heyform/heyform) | AGPL-3.0 | Web browser | [Formbricks](https://github.com/formbricks/formbricks) (paid parts), [OpnForm](https://github.com/OpnForm/OpnForm) (paid parts), [LimeSurvey](https://github.com/LimeSurvey/LimeSurvey) |  |
| **SurveyMonkey** | Exists | [LimeSurvey](https://github.com/LimeSurvey/LimeSurvey) | GPL-2.0 | Web browser | [HeyForm](https://github.com/heyform/heyform), [Formbricks](https://github.com/formbricks/formbricks) (paid parts) |  |
| **Microsoft Visio** | Exists | [draw.io](https://github.com/jgraph/drawio) | Apache-2.0 | Mac, Windows, Linux, Web browser | [Excalidraw](https://github.com/excalidraw/excalidraw) |  |
| **Lucidchart** | Exists | [draw.io](https://github.com/jgraph/drawio) | Apache-2.0 | Mac, Windows, Linux, Web browser | [Excalidraw](https://github.com/excalidraw/excalidraw) |  |
| **Microsoft Project** | Exists | [OpenProject](https://github.com/opf/openproject) | GPL-3.0 | Web browser | [GanttProject](https://github.com/bardsoftware/ganttproject) |  |
| **Calendly** | Exists | [Cal.diy (was Cal.com)](https://github.com/calcom/cal.diy) | MIT | Web browser | [Easy!Appointments](https://github.com/alextselegidis/easyappointments), [Rallly](https://github.com/lukevella/rallly) |  |
| **Doodle** | Exists | [Rallly](https://github.com/lukevella/rallly) | AGPL-3.0 | Web browser |  |  |
| **Eventbrite** | Exists | [pretix](https://github.com/pretix/pretix) | AGPL-3.0 | Web browser | [Hi.Events](https://github.com/HiEventsDev/Hi.Events) (paid parts) |  |
| **Gamma** | Exists | [Presenton](https://github.com/presenton/presenton) | Apache-2.0 | Mac, Windows, Linux, Web browser | [reveal.js](https://github.com/hakimel/reveal.js), [ALLWEONE Presentation AI](https://github.com/allweonedev/presentation-ai) |  |
| **Grammarly** | New, unproven | [GemType](https://github.com/riponcm/GemType) (new) | GPL-3.0 | Mac, Windows, Linux, iOS, Android, Web browser | [Harper](https://github.com/Automattic/harper), [LanguageTool](https://github.com/languagetool-org/languagetool), [Meboki](https://github.com/mebokihq/meboki) (new) | GemType works everywhere you type and sends the text to Google. Meboki keeps it on your Mac. |
| **DeepL Pro** | Missing: partly covered | [LibreTranslate](https://github.com/LibreTranslate/LibreTranslate) | AGPL-3.0 | Web browser |  | Translation quality is the gap. |
| **DocuWare and M-Files** | Exists | [Paperless-ngx](https://github.com/paperless-ngx/paperless-ngx) | GPL-3.0 | Web browser |  |  |
| **Resume.io and Zety** | Exists | [Reactive Resume](https://github.com/reactive-resume/reactive-resume) | MIT | Android, Web browser |  |  |
| **MindManager and XMind** | Exists | [Freeplane](https://github.com/freeplane/freeplane) | GPL-2.0 | Mac, Windows, Linux |  |  |
| **Final Draft** | Exists | [Story Architect](https://github.com/story-apps/starc) | GPL-3.0 | Mac, Windows, Linux | [Beat](https://github.com/lmparppei/Beat), [Trelby](https://github.com/trelby/trelby) (stopped) | Beat is for the Mac only. Story Architect runs on Windows and Linux too. |
| **Trados and memoQ** | Exists | [MateCat](https://github.com/matecat/MateCat) | LGPL-3.0 | Web browser |  |  |
| **Qualtrics** | Exists | [LimeSurvey](https://github.com/LimeSurvey/LimeSurvey) | GPL-2.0 | Web browser | [Formbricks](https://github.com/formbricks/formbricks) (paid parts) |  |
| **SurveyCTO and CommCare** | Exists | [ODK Collect](https://github.com/getodk/collect) | Apache-2.0 | Android | [KoboToolbox](https://github.com/kobotoolbox/kpi) |  |
| **HotDocs and Contract Express** | Exists | [docassemble](https://github.com/jhpyle/docassemble) | MIT | Web browser |  |  |

## Notes, wikis and writing

| Paid tool | Status | Try first | Licence | Runs on | Others | Note |
| --- | --- | --- | --- | --- | --- | --- |
| **Notion** | Exists | [Macro](https://github.com/macro-inc/macro) | AGPL-3.0 | iOS, Android, Web browser | [AFFiNE](https://github.com/toeverything/AFFiNE) (paid parts), [Docmost](https://github.com/docmost/docmost) (paid parts), [AppFlowy](https://github.com/AppFlowy-IO/AppFlowy) (paid parts, quiet), [Colanode](https://github.com/colanode/colanode), [SiYuan](https://github.com/siyuan-note/siyuan), [Trilium Notes](https://github.com/TriliumNext/Trilium), [Alexandrie](https://github.com/Smaug6739/Alexandrie), [APITable](https://github.com/apitable/apitable) (quiet), [Outline](https://github.com/outline/outline) (not open source), [Anytype](https://github.com/anyproto/anytype-ts) (not open source) | Macro is open throughout and joins documents to mail, tasks and calls. Colanode is still beta. |
| **Confluence** | Exists | [Wiki.js](https://github.com/requarks/wiki) | AGPL-3.0 | Web browser | [BookStack](https://github.com/BookStackApp/BookStack), [XWiki](https://github.com/xwiki/xwiki-platform), [Docmost](https://github.com/docmost/docmost) (paid parts), [Outline](https://github.com/outline/outline) (not open source) |  |
| **Coda** | Missing: partly covered | [Grist](https://github.com/gristlabs/grist-core) | Apache-2.0 | Mac, Windows, Linux, Web browser | [Macro](https://github.com/macro-inc/macro), [APITable](https://github.com/apitable/apitable) (quiet), [Docmost](https://github.com/docmost/docmost) (paid parts), [Baserow](https://github.com/baserow/baserow) (paid parts) | Documents and tables exist separately, not as one tool. |
| **Evernote** | Exists | [Joplin](https://github.com/laurent22/joplin) | AGPL-3.0 | Mac, Windows, Linux, iOS, Android | [Notesnook](https://github.com/streetwriters/notesnook), [Trilium Notes](https://github.com/TriliumNext/Trilium) |  |
| **Microsoft OneNote** | New, unproven | [NoteCraft](https://github.com/AlienTechSoftware/notecraft) (new) | Apache-2.0 | Mac, Windows, Linux, Android, Web browser | [Joplin](https://github.com/laurent22/joplin), [Trilium Notes](https://github.com/TriliumNext/Trilium), [Xournal++](https://github.com/xournalpp/xournalpp) | NoteCraft aims at all of it and calls itself alpha. |
| **Obsidian Sync and Publish** | Exists | [Logseq](https://github.com/logseq/logseq) | AGPL-3.0 | Mac, Windows, Linux, iOS, Android | [Trilium Notes](https://github.com/TriliumNext/Trilium), [Joplin](https://github.com/laurent22/joplin), [Zettlr](https://github.com/Zettlr/Zettlr), [SilverBullet](https://github.com/silverbulletmd/silverbullet) |  |
| **Goodnotes** | Exists, falls short | [Saber](https://github.com/saber-notes/saber) | GPL-3.0 | Mac, Windows, Linux, iOS, Android | [Xournal++](https://github.com/xournalpp/xournalpp), [Rnote](https://github.com/flxzt/rnote) | Saber can't read your handwriting, so you can't search your notes. ([source](https://github.com/saber-notes/saber/issues/711)) |
| **Airtable** | Exists | [Teable](https://github.com/teableio/teable) | AGPL-3.0 | Web browser | [APITable](https://github.com/apitable/apitable) (quiet), [Baserow](https://github.com/baserow/baserow) (paid parts), [NocoDB](https://github.com/nocodb/nocodb) (not open source), [Grist](https://github.com/gristlabs/grist-core) |  |
| **Scrivener** | Exists | [novelWriter](https://github.com/saga-soft/novelWriter) | GPL-3.0 | Mac, Windows, Linux | [Manuskript](https://github.com/olivierkes/manuskript) |  |
| **Overleaf Premium** | Exists | [Overleaf Community Edition](https://github.com/overleaf/overleaf) | AGPL-3.0 | Web browser | [Typst](https://github.com/typst/typst) |  |
| **EndNote** | Exists | [Zotero](https://github.com/zotero/zotero) | AGPL-3.0 | Mac, Windows, Linux, iOS | [JabRef](https://github.com/JabRef/jabref) |  |
| **Quizlet Plus** | Exists | [Anki](https://github.com/ankitects/anki) | AGPL-3.0 | Mac, Windows, Linux, iOS, Android |  |  |

## Email, chat and calls

| Paid tool | Status | Try first | Licence | Runs on | Others | Note |
| --- | --- | --- | --- | --- | --- | --- |
| **Slack** | Exists | [Zulip](https://github.com/zulip/zulip) | Apache-2.0 | Mac, Windows, Linux, iOS, Android, Web browser | [Rocket.Chat](https://github.com/RocketChat/Rocket.Chat) (paid parts), [Mattermost](https://github.com/mattermost/mattermost) (paid parts), [Element Web](https://github.com/element-hq/element-web) |  |
| **Microsoft Teams** | Exists | [Nextcloud](https://github.com/nextcloud/server) | AGPL-3.0 | Mac, Windows, Linux, iOS, Android, Web browser | [Jitsi Meet](https://github.com/jitsi/jitsi-meet), [Zulip](https://github.com/zulip/zulip), [Element Web](https://github.com/element-hq/element-web), [Macro](https://github.com/macro-inc/macro), [Nextcloud Talk](https://github.com/nextcloud/spreed) | Chat, calls, files and calendar in one place. Calls with many people need an extra server. |
| **Zoom** | Exists | [Jitsi Meet](https://github.com/jitsi/jitsi-meet) | Apache-2.0 | Mac, Windows, Linux, iOS, Android, Web browser | [BigBlueButton](https://github.com/bigbluebutton/bigbluebutton) |  |
| **Discord Nitro** | New, unproven | [Fluxer](https://github.com/fluxerapp/fluxer) (new) | AGPL-3.0 | Mac, Windows, Linux, iOS, Android, Web browser | [Element Web](https://github.com/element-hq/element-web), [Mumble](https://github.com/mumble-voip/mumble), [Stoat (was Revolt)](https://github.com/stoatchat/stoatchat), [Haven](https://github.com/ancsemi/Haven) (new) |  |
| **Superhuman** | Exists | [Macro](https://github.com/macro-inc/macro) | AGPL-3.0 | iOS, Android, Web browser | [Mailspring](https://github.com/Foundry376/Mailspring), [Thunderbird](https://github.com/thunderbird/thunderbird-desktop), [MailCraft](https://github.com/UCSLabs/mailcraft) (new), [Inbox Zero](https://github.com/elie222/inbox-zero) (paid parts) |  |
| **Microsoft Outlook** | Exists | [Thunderbird](https://github.com/thunderbird/thunderbird-desktop) | MPL-2.0 | Mac, Windows, Linux, Android | [MailCraft](https://github.com/UCSLabs/mailcraft) (new), [Mailspring](https://github.com/Foundry376/Mailspring) |  |
| **Microsoft Exchange** | Exists | [mailcow](https://github.com/mailcow/mailcow-dockerized) | GPL-3.0 | Web browser | [Stalwart](https://github.com/stalwartlabs/stalwart) (paid parts) |  |
| **Twilio** | Exists | [Somleng](https://github.com/somleng/somleng) | MIT | Web browser | [Fonoster](https://github.com/fonoster/fonoster), [Asterisk](https://github.com/asterisk/asterisk), [jambonz](https://github.com/jambonz/jambonz-feature-server) | The software exists. Phone numbers still come from a carrier. |
| **Intercom** | Exists | [Quackback](https://github.com/QuackbackIO/quackback) | AGPL-3.0 | Web browser | [OpenDesk](https://github.com/useopendesk/opendesk) (new), [Chatwoot](https://github.com/chatwoot/chatwoot) (paid parts), [Libredesk](https://github.com/abhinavxd/libredesk) |  |
| **Zendesk** | Exists | [Zammad](https://github.com/zammad/zammad) | AGPL-3.0 | Web browser | [FreeScout](https://github.com/freescout-help-desk/freescout), [Frappe Helpdesk](https://github.com/frappe/helpdesk), [Libredesk](https://github.com/abhinavxd/libredesk), [Chatwoot](https://github.com/chatwoot/chatwoot) (paid parts) |  |
| **Loom** | Exists | [Cap](https://github.com/CapSoftware/Cap) | AGPL-3.0 | Mac, Windows, Linux, Web browser | [OBS Studio](https://github.com/obsproject/obs-studio), [Screenity](https://github.com/alyssaxuu/screenity) |  |
| **WeTransfer Pro** | Exists | [Send](https://github.com/timvisee/send) | MPL-2.0 | Web browser |  |  |
| **TeamSpeak** | Exists | [Mumble](https://github.com/mumble-voip/mumble) | BSD | Mac, Windows, Linux |  |  |

## Marketing, websites and publishing

| Paid tool | Status | Try first | Licence | Runs on | Others | Note |
| --- | --- | --- | --- | --- | --- | --- |
| **Mailchimp** | Exists | [listmonk](https://github.com/knadh/listmonk) | AGPL-3.0 | Web browser | [Mautic](https://github.com/mautic/mautic), [Keila](https://github.com/pentacent/keila) |  |
| **SendGrid** | Exists | [Postal](https://github.com/postalserver/postal) | MIT | Web browser | [Plunk](https://github.com/useplunk/plunk), [useSend](https://github.com/usesend/useSend) |  |
| **Customer.io** | Exists | [Mautic](https://github.com/mautic/mautic) | GPL-3.0 | Web browser | [Dittofeed](https://github.com/dittofeed/dittofeed), [Laudspeaker](https://github.com/laudspeaker/laudspeaker) (paid parts, quiet) |  |
| **Courier** | Missing: paid parts only | [Novu](https://github.com/novuhq/novu) (paid parts) | MIT | Web browser |  | Novu sends through every channel. Some features need a paid licence. |
| **HubSpot** | Missing: partly covered | [Krayin CRM](https://github.com/krayin/laravel-crm) | MIT | Web browser | [Mautic](https://github.com/mautic/mautic), [EspoCRM](https://github.com/espocrm/espocrm), [Twenty](https://github.com/twentyhq/twenty) (paid parts) | Marketing and sales exist separately. Nothing joins them cleanly. |
| **Hootsuite and Buffer** | Exists | [Postiz](https://github.com/gitroomhq/postiz-app) | AGPL-3.0 | Web browser | [Mixpost](https://github.com/inovector/mixpost) |  |
| **Linktree Pro** | Exists | [LinkStack](https://github.com/LinkStackOrg/LinkStack) | AGPL-3.0 | Web browser |  |  |
| **Bitly** | Exists | [Kutt](https://github.com/thedevs-network/kutt) | MIT | Web browser | [Shlink](https://github.com/getshlink/shlink), [Dub](https://github.com/dubinc/dub.link) (paid parts) |  |
| **Substack and Medium** | Exists | [Ghost](https://github.com/TryGhost/Ghost) | MIT | Web browser |  |  |
| **Circle** | Exists | [Discourse](https://github.com/discourse/discourse) | GPL-2.0 | Web browser | [NodeBB](https://github.com/NodeBB/NodeBB) |  |
| **Squarespace and Wix** | Exists | [WordPress](https://github.com/WordPress/WordPress) | GPL-2.0 | Web browser | [GrapesJS](https://github.com/GrapesJS/grapesjs), [Silex](https://github.com/silexlabs/Silex), [Instatic](https://github.com/CoreBunch/Instatic) (new) |  |
| **Webflow** | New, unproven | [Webstudio](https://github.com/webstudio-is/webstudio) (paid parts) | AGPL-3.0 | Web browser | [Instatic](https://github.com/CoreBunch/Instatic) (new), [GrapesJS](https://github.com/GrapesJS/grapesjs), [Silex](https://github.com/silexlabs/Silex) | Instatic is open and is from this year. Webstudio is older, and its animation engine is under a closed licence. ([source](https://github.com/webstudio-is/webstudio/blob/main/packages/sdk-components-animation/LICENSE)) |
| **Contentful** | Exists | [Payload](https://github.com/payloadcms/payload) | MIT | Web browser | [Directus](https://github.com/directus/directus), [Strapi](https://github.com/strapi/strapi) (paid parts) |  |
| **Google Analytics 360** | Exists | [Umami](https://github.com/umami-software/umami) | MIT | Web browser | [Plausible CE](https://github.com/plausible/analytics), [Matomo](https://github.com/matomo-org/matomo), [Rybbit](https://github.com/rybbit-io/rybbit) |  |
| **Hotjar and FullStory** | Exists | [Betterlytics](https://github.com/betterlytics/betterlytics) | AGPL-3.0 | Web browser | [OpenReplay](https://github.com/openreplay/openreplay) (paid parts), [ClickStack](https://github.com/ClickHouse/ClickStack), [PostHog](https://github.com/PostHog/posthog) (paid parts) |  |
| **Mixpanel and Amplitude** | Exists | [Rybbit](https://github.com/rybbit-io/rybbit) | AGPL-3.0 | Web browser | [OpenPanel](https://github.com/Openpanel-dev/openpanel), [PostHog](https://github.com/PostHog/posthog) (paid parts), [Matomo](https://github.com/matomo-org/matomo) |  |
| **Segment** | Exists | [Jitsu](https://github.com/jitsucom/jitsu) | MIT | Web browser | [RudderStack](https://github.com/rudderlabs/rudder-server) (not open source) |  |
| **Semrush and Ahrefs** | New, unproven | [OpenSEO](https://github.com/every-app/open-seo) (new) | MIT | Web browser | [SerpBear](https://github.com/towfiqi/serpbear) | The app is open. The search data behind it is still bought from a provider. |
| **Vimeo and Wistia** | Exists | [PeerTube](https://github.com/Chocobozzz/PeerTube) | AGPL-3.0 | Web browser | [MediaCMS](https://github.com/mediacms-io/mediacms) |  |
| **Meetup** | Exists | [Mobilizon](https://framagit.org/kaihuri/mobilizon) | AGPL-3.0 | Web browser |  |  |
| **Pendo and Appcues** | Missing: paid parts only | [Usertour](https://github.com/usertour/usertour) (paid parts) | MIT | Web browser | [Flinders](https://github.com/tartanunicorn/flinders) (quiet, new) | Usertour does tours and checklists, and some features need a paid licence. Flinders is open and does tours only. |
| **Cookiebot** | Exists | [c15t](https://github.com/c15t/c15t) | Apache-2.0 | Web browser | [Klaro](https://github.com/kiprotect/klaro) (stopped) |  |
| **Mentimeter and Slido** | Exists | [Claper](https://github.com/ClaperCo/Claper) | AGPL-3.0 | Web browser | [ClassQuiz](https://github.com/mawoka-myblock/ClassQuiz) |  |
| **Optimizely and Wingify (VWO)** | Missing: paid parts only | [GrowthBook](https://github.com/growthbook/growthbook) (paid parts) | MIT | Web browser |  |  |
| **Bynder and Brandfolder** | Exists | [Phraseanet](https://github.com/alchemy-fr/Phraseanet) | GPL-3.0 | Web browser | [ResourceSpace](https://github.com/resourcespace/resourcespace) |  |
| **Yodeck and ScreenCloud** | Exists | [Anthias](https://github.com/Screenly/Anthias) | GPL-2.0 | Web browser, Its own device | [Xibo](https://github.com/xibosignage/xibo-cms) |  |
| **Brandwatch and Mention** | Missing: partly covered | [OpenMagpie](https://github.com/obris-dev/openmagpie) (paid parts, new) | Apache-2.0 | Web browser |  | OpenMagpie collects posts from a command line. Charts, alerts and a screen to work in are missing. |
| **AppsFlyer and Branch** | Missing: partly covered | [LinkForty](https://github.com/LinkForty/core) | AGPL-3.0 | iOS, Android, Web browser |  | Links into an app are covered. Counting which advert led to an install is not. |
| **Google Ad Manager 360** | Exists | [Revive Adserver](https://github.com/revive-adserver/revive-adserver) | GPL-2.0 | Web browser |  |  |
| **Patreon and Ko-fi** | Missing: partly covered | [Ghost](https://github.com/TryGhost/Ghost) | MIT | Web browser | [Liberapay](https://github.com/liberapay/liberapay.com)\*, [Open Collective](https://github.com/opencollective/opencollective-frontend) | Liberapay takes regular gifts. Members' posts and downloads tied to payments are missing. |

## Projects, tasks and time

| Paid tool | Status | Try first | Licence | Runs on | Others | Note |
| --- | --- | --- | --- | --- | --- | --- |
| **Jira** | Exists | [Plane](https://github.com/makeplane/plane) | AGPL-3.0 | Web browser | [OpenProject](https://github.com/opf/openproject), [Huly](https://github.com/hcengineering/platform), [Redmine](https://github.com/redmine/redmine), [Taiga](https://github.com/taigaio/taiga-back) |  |
| **Linear** | Exists | [Plane](https://github.com/makeplane/plane) | AGPL-3.0 | Web browser | [Huly](https://github.com/hcengineering/platform) |  |
| **Asana** | Exists | [OpenProject](https://github.com/opf/openproject) | GPL-3.0 | Web browser | [Plane](https://github.com/makeplane/plane), [Leantime](https://github.com/Leantime/leantime), [Vikunja](https://github.com/go-vikunja/vikunja) |  |
| **monday.com** | Missing: partly covered | [OpenProject](https://github.com/opf/openproject) | GPL-3.0 | Web browser | [Leantime](https://github.com/Leantime/leantime), [Worklenz](https://github.com/Worklenz/worklenz), [APITable](https://github.com/apitable/apitable) (quiet), [Baserow](https://github.com/baserow/baserow) (paid parts), [Focalboard](https://github.com/mattermost-community/focalboard) (paid parts, stopped) | The flexible board that anyone can reshape is missing. |
| **Trello Premium** | Exists | [WeKan](https://github.com/wekan/wekan) | MIT | Web browser | [Kanboard](https://github.com/kanboard/kanboard), [Vikunja](https://github.com/go-vikunja/vikunja), [PLANKA](https://github.com/plankanban/planka) (not open source) |  |
| **ClickUp** | Exists | [Huly](https://github.com/hcengineering/platform) | EPL-2.0 | Web browser | [Worklenz](https://github.com/Worklenz/worklenz), [Plane](https://github.com/makeplane/plane), [OpenProject](https://github.com/opf/openproject), [Kaneo](https://github.com/usekaneo/kaneo), [Tuff](https://github.com/usetuff/tuff) (new) |  |
| **Todoist Pro** | Exists | [Super Productivity](https://github.com/super-productivity/super-productivity) | MIT | Mac, Windows, Linux, iOS, Android, Web browser | [Vikunja](https://github.com/go-vikunja/vikunja) |  |
| **Toggl Track** | Exists | [solidtime](https://github.com/solidtime-io/solidtime) | AGPL-3.0 | Web browser | [Kimai](https://github.com/kimai/kimai), [ActivityWatch](https://github.com/ActivityWatch/activitywatch) |  |
| **Harvest** | Exists | [Kimai](https://github.com/kimai/kimai) | AGPL-3.0 | Web browser | [solidtime](https://github.com/solidtime-io/solidtime) |  |
| **Canny** | Exists | [Fider](https://github.com/getfider/fider) | AGPL-3.0 | Web browser | [LogChimp](https://github.com/logchimp/logchimp) (paid parts) |  |
| **Atlassian Statuspage** | Exists | [Uptime Kuma](https://github.com/louislam/uptime-kuma) | MIT | Web browser | [OpenStatus](https://github.com/openstatusHQ/openstatus), [Cachet](https://github.com/cachethq/cachet) (not open source), [Gatus](https://github.com/TwiN/gatus) |  |
| **Miro** | New, unproven | [HyCanvas](https://github.com/hyscaler/HyCanvas) (new) | AGPL-3.0 | Web browser | [Excalidraw](https://github.com/excalidraw/excalidraw), [Drawnix](https://github.com/plait-board/drawnix), [WBO](https://github.com/lovasoa/whitebophir), [Nextcloud Whiteboard](https://github.com/nextcloud/whiteboard), [AFFiNE](https://github.com/toeverything/AFFiNE) (paid parts), [tldraw](https://github.com/tldraw/tldraw) (not open source) | HyCanvas has sticky notes, a timer and voting, and is a few months old. |

## Images and design

| Paid tool | Status | Try first | Licence | Runs on | Others | Note |
| --- | --- | --- | --- | --- | --- | --- |
| **Adobe Photoshop** | Exists, falls short | [Krita](https://github.com/KDE/krita) | GPL-3.0 | Mac, Windows, Linux, Android | [GIMP](https://github.com/GNOME/gimp), [PhotoCraft](https://github.com/storytold/photocraft) (new), [Graphite](https://github.com/GraphiteEditor/Graphite), [Compositor](https://github.com/robbietilton/Compositor) (new) | GIMP can't edit in CMYK, the colours print shops use, and its adjustment layers aren't finished. Krita has both and is made for painting. ([source](https://developer.gimp.org/core/roadmap/)) |
| **Adobe Lightroom** | Exists | [darktable](https://github.com/darktable-org/darktable) | GPL-3.0 | Mac, Windows, Linux | [RawTherapee](https://github.com/RawTherapee/RawTherapee), [LightCraft](https://github.com/storytold/lightcraft) (new), [RapidRAW](https://github.com/CyberTimon/RapidRAW), [digiKam](https://invent.kde.org/graphics/digikam) |  |
| **Adobe Illustrator** | Exists, falls short | [Inkscape](https://gitlab.com/inkscape/inkscape) | GPL-2.0-or-later | Mac, Windows, Linux | [VectorCraft](https://github.com/storytold/vectorcraft) (new), [Graphite](https://github.com/GraphiteEditor/Graphite) | Inkscape can't export in CMYK, the colours print shops use. Version 1.5 is being tested with a new PDF engine. ([source](https://inkscape.org/learn/faq/)) |
| **Adobe InDesign** | Exists | [Scribus](https://github.com/scribusproject/scribus) | GPL-2.0-or-later | Mac, Windows, Linux | [DesignCraft](https://github.com/storytold/designcraft) (new) |  |
| **Figma** | Exists | [Penpot](https://github.com/penpot/penpot) | MPL-2.0 | Web browser | [FigCraft](https://github.com/storytold/figcraft) (new) |  |
| **Canva Pro** | New, unproven | [Canvix](https://github.com/mir-ashiq/canvix) (new) | MIT | Web browser | [HyCanvas](https://github.com/hyscaler/HyCanvas) (new), [Doory](https://github.com/shaongitbd/doory) (new), [Penpot](https://github.com/penpot/penpot), [Inkscape](https://gitlab.com/inkscape/inkscape) | Three young projects do this. None has the template library people pay Canva for. |
| **Procreate** | New, unproven | [Capy Canvas](https://github.com/capyatelier/capycanvas) (new) | Apache-2.0 | Mac, Windows, Linux, iOS, Android, Web browser | [Krita](https://github.com/KDE/krita) | Capy Canvas runs on the iPad and is a few months old. |
| **Snagit and CleanShot X** | Exists | [ShareX](https://github.com/ShareX/ShareX) | GPL-3.0 | Mac, Windows, Linux | [Flameshot](https://github.com/flameshot-org/flameshot), [ksnip](https://github.com/ksnip/ksnip) |  |
| **Topaz Gigapixel** | Exists | [Upscayl](https://github.com/upscayl/upscayl) | AGPL-3.0 | Mac, Windows, Linux | [QualityScaler](https://github.com/Djdefrag/QualityScaler), [Local Upscale](https://github.com/HerRei/local-upscale) (new), [chaiNNer](https://github.com/chaiNNer-org/chaiNNer) | Upscayl's rewrite is under way on a side branch. |
| **Midjourney** | Exists | [ComfyUI](https://github.com/Comfy-Org/ComfyUI) | GPL-3.0 | Mac, Windows, Linux | [InvokeAI](https://github.com/invoke-ai/InvokeAI) | The app is open. Each image model has its own licence. |
| **Glyphs and FontLab** | Exists, falls short | [FontForge](https://github.com/fontforge/fontforge) | GPL-3.0 | Mac, Windows, Linux | [Fontra](https://github.com/fontra/fontra) | FontForge can't make variable fonts. Fontra is built around them and still in development. ([source](https://github.com/fontforge/fontforge/issues/2882)) |
| **Aseprite** | Exists | [Pixelorama](https://github.com/Orama-Interactive/Pixelorama) | MIT | Mac, Windows, Linux, Android, Web browser | [LibreSprite](https://github.com/LibreSprite/LibreSprite) |  |
| **remove.bg** | Exists | [Rembg](https://github.com/danielgatis/rembg) | MIT | Mac, Windows, Linux |  | A command and a small server, not a polished app. |
| **CorelDRAW** | Exists, falls short | [Inkscape](https://gitlab.com/inkscape/inkscape) | GPL-2.0-or-later | Mac, Windows, Linux | [Scribus](https://github.com/scribusproject/scribus) | Inkscape can't export in CMYK, the colours print shops use. ([source](https://inkscape.org/learn/faq/)) |
| **Photo Mechanic and Aftershoot** | New, unproven | [Facet](https://github.com/ncoevoet/facet) (new) | MIT | Mac, Windows, Linux, Web browser | [AfterFrame](https://github.com/YIWANG3/AfterFrame) (new), [PixCull](https://github.com/ChrisChen667788/pixcull) (new) |  |
| **Helicon Focus** | Exists | [Shine Stacker](https://github.com/lucalista/shinestacker) | LGPL-3.0 | Mac, Windows, Linux | [focus-stack](https://github.com/PetteriAimonen/focus-stack) (quiet) |  |
| **Clip Studio Paint** | Exists | [Krita](https://github.com/KDE/krita) | GPL-3.0 | Mac, Windows, Linux, Android |  |  |
| **Electric Quilt** | Missing |  |  |  |  | Drawing quilt blocks, trying fabrics and printing the cutting plan. |
| **Pantone Connect** | Missing |  |  |  |  | The HLC Colour Atlas gives open values for colours in print and on screen. An app for it, and printers who agree on it, are missing. ([source](https://www.freiefarbe.de/en/thema-farbe/hlc-colour-atlas/)) |

## 3D and game making

| Paid tool | Status | Try first | Licence | Runs on | Others | Note |
| --- | --- | --- | --- | --- | --- | --- |
| **Adobe Substance 3D Painter** | Exists | [ArmorPaint](https://github.com/armory3d/armory) | Zlib | Mac, Windows, Linux, iOS, Android | [TextureCraft](https://github.com/storytold/texturecraft) (new), [SubCraft](https://github.com/Aalzard/subcraft) (new), [Blender](https://github.com/blender/blender), [Material Maker](https://github.com/RodZill4/material-maker), [Ucupaint](https://github.com/ucupumar/ucupaint) | TextureCraft works most like Painter and is a few months old. ArmorPaint has been around for years. |
| **Adobe Substance 3D Designer** | Exists | [Material Maker](https://github.com/RodZill4/material-maker) | MIT | Mac, Windows, Linux | [MaterialCraft](https://github.com/storytold/materialcraft) (new), [Blender](https://github.com/blender/blender) |  |
| **Cleaning up AI-generated 3D models (Magics, Netfabb, Quad Remesher)** | New, unproven | [Meshwright Studio](https://github.com/GeekatplayStudio/Meshwright) (new) | MIT | Windows | [Blender](https://github.com/blender/blender), [meshoptimizer](https://github.com/zeux/meshoptimizer), [CGAL](https://github.com/CGAL/cgal), [MeshLab](https://github.com/cnr-isti-vclab/meshlab), [AutoRemesher](https://github.com/huxingyi/autoremesher), [trimesh](https://github.com/mikedh/trimesh), [Manifold](https://github.com/elalish/manifold), [PyMeshFix](https://github.com/pyvista/pymeshfix), [CurioMesh](https://github.com/CurioCrafter/CurioMesh), [Sculta](https://github.com/wrong-nebula/sculta) (new), [mesh-repair-mcp](https://github.com/alphadl/mesh-repair-mcp) (new), [MeshRight](https://github.com/Huzy85/MeshRight) (new), [PyMeshLab](https://github.com/cnr-isti-vclab/PyMeshLab) (quiet), [Instant Meshes](https://github.com/wjakob/instant-meshes) (stopped), [xatlas](https://github.com/jpcy/xatlas) (stopped), [QRemeshify](https://github.com/ksami/QRemeshify) (stopped), [QuadriFlow](https://github.com/hjwdzh/QuadriFlow) (stopped), [MeshLib](https://github.com/MeshInspector/MeshLib) (not open source) | Meshwright repairs, rebuilds, unwraps and re-textures in one app. It is made for Windows and has no smoothing step. |
| **Maya, 3ds Max and Cinema 4D** | Exists | [Blender](https://github.com/blender/blender) | GPL | Mac, Windows, Linux |  |  |
| **ZBrush** | New, unproven | [OxyBrush](https://github.com/crisprintsstuff/OxyBrush) (new) | Apache-2.0 | Mac, Windows, Linux | [Blender](https://github.com/blender/blender) | Very dense models and automatic retopology are behind. |
| **Houdini** | Missing: partly covered | [Blender](https://github.com/blender/blender) | GPL | Mac, Windows, Linux |  | Blender's node system covers a small part of it. |
| **Unity** | Exists, falls short | [Godot](https://github.com/godotengine/godot) | MIT | Mac, Windows, Linux, Android, Web browser | [GDevelop](https://github.com/4ian/GDevelop) | Games for PlayStation, Xbox and Switch go through another company until Godot's own route opens in 2027. ([source](https://godotengine.org/consoles/)) |
| **GameMaker** | Exists | [Godot](https://github.com/godotengine/godot) | MIT | Mac, Windows, Linux, Android, Web browser | [GDevelop](https://github.com/4ian/GDevelop) |  |
| **Meshy, Tripo and Rodin** | New, unproven | [Modly](https://github.com/lightningpixel/modly) (new) | MIT | Mac, Windows, Linux | [ComfyUI](https://github.com/Comfy-Org/ComfyUI), [TRELLIS.2](https://github.com/microsoft/TRELLIS.2) (quiet), [Hunyuan3D 2.1](https://github.com/Tencent-Hunyuan/Hunyuan3D-2.1) (not open source, quiet) | Runs on your own graphics card. Each model has its own licence. |
| **KeyShot** | New, unproven | [Kaamos](https://github.com/AtomiLabSlop/kaamos) (new) | AGPL-3.0 | Web browser | [FormShot](https://github.com/nodemode-dev/formshot) (new), [Rendre](https://github.com/philrenato/rendre-mac) (new), [Pathtråcer](https://github.com/gummianden/pathtraacer) (new), [Blender](https://github.com/blender/blender), [MuTracer](https://github.com/pissang/mutracer) (new) | Four projects aim at it, all started since October 2026. Kaamos opens CAD files in a browser. We are building Materialism there too, on MuTracer. |
| **Marmoset Toolbag** | Missing: partly covered | [Blender](https://github.com/blender/blender) | GPL | Mac, Windows, Linux | [TextureCraft](https://github.com/storytold/texturecraft) (new) | Baking exists. Quick, good-looking presentation renders in one app do not. |
| **RizomUV** | New, unproven | [EasyUV](https://github.com/lburdier/EasyUV) (new) | GPL-3.0 | Windows | [Blender](https://github.com/blender/blender), [foil](https://github.com/codepawl/foil) (new), [Intelligent UV Mapping](https://github.com/PieroFra/intelligent_uv) (new), [xatlas](https://github.com/jpcy/xatlas) (stopped), [UVgami](https://github.com/danielboxer/UVgami) (paid parts) | On an AI-made tank EasyUV cut about a quarter of the pieces Blender's automatic unwrap did. It packs them loosely, and it is for Windows only. |
| **V-Ray and Octane** | Exists | [LuxCoreRender](https://github.com/LuxCoreRender/LuxCore) | Apache-2.0 | Mac, Windows, Linux | [Cycles](https://github.com/blender/cycles), [Blender](https://github.com/blender/blender) |  |
| **Agisoft Metashape and RealityCapture** | Exists | [Meshroom](https://github.com/alicevision/Meshroom) | MPL-2.0 | Windows, Linux | [WebODM](https://github.com/WebODM/WebODM), [COLMAP](https://github.com/colmap/colmap) |  |
| **Move AI and Rokoko** | Exists | [FreeMoCap](https://github.com/freemocap/freemocap) | AGPL-3.0 | Mac, Windows, Linux |  |  |
| **Marvelous Designer and CLO** | New, unproven | [FashionCraft](https://github.com/opopina/fashioncraft) (new) | MIT | Mac, Windows, Linux | [Blender](https://github.com/blender/blender), [Seamly2D](https://github.com/FashionFreedom/Seamly2D) |  |
| **Character Creator** | Exists, short of people | [Blender](https://github.com/blender/blender) | GPL | Mac, Windows, Linux | [MakeHuman](https://github.com/makehumancommunity/makehuman) (stopped) |  |
| **Gaea and World Machine** | Exists | [Hesiod](https://github.com/ottolink-dev/Hesiod) | GPL-3.0 | Mac, Windows, Linux |  |  |
| **SpeedTree** | New, unproven | [Grove](https://github.com/opencodepers/grove) (new) | MIT | Windows | [Blender](https://github.com/blender/blender), [EZ-Tree](https://github.com/dgreenheck/ez-tree) | Grove adds wind and levels of detail, and is weeks old. |
| **Lumion, Enscape and Twinmotion** | Missing: partly covered | [Blender](https://github.com/blender/blender) | GPL | Mac, Windows, Linux | [Bonsai (IfcOpenShell)](https://github.com/IfcOpenShell/IfcOpenShell) | Blender renders buildings well. One-click scenes from a building model are missing. |
| **Spine** | Exists | [SkelForm](https://github.com/Retropaint/SkelForm) | GPL-3.0 | Mac, Windows, Linux | [Rigby2D](https://github.com/jaisurya-dev-art/rigby2d) (new) |  |
| **Live2D Cubism** | New, unproven | [Umamo](https://github.com/umamoorg/umamo) (new) | GPL-3.0 | Mac, Windows, Linux, Android | [Iki](https://github.com/zeikar/iki) (new), [Inochi Creator](https://github.com/Inochi2D/inochi-creator) (stopped) | Umamo works with Live2D files. The young ones are busy, and Inochi Creator has paused. |
| **Rive** | New, unproven | [Lumetrope](https://github.com/thisisprabhat/lumetrope) (new) | MIT | Mac, Windows, Linux, Web browser | [Lottie Open Studio](https://github.com/marciogranzotto/lottie-tools) (quiet) | Lumetrope makes Lottie animations that react to the user. It is months old. |
| **FMOD and Wwise** | Missing: partly covered | [Amplitude Audio SDK](https://github.com/AmplitudeAudio/sdk) | Apache-2.0 | Mac, Windows, Linux, iOS, Android |  | The sound engine exists. The app where a sound designer builds the mix does not. |
| **PlayFab** | Exists | [Nakama](https://github.com/heroiclabs/nakama) | Apache-2.0 | Mac, Windows, Linux |  |  |
| **Unreal Engine** | Missing: partly covered | [Godot](https://github.com/godotengine/godot) | MIT | Mac, Windows, Linux, Android, Web browser | [Bevy](https://github.com/bevyengine/bevy), [O3DE](https://github.com/o3de/o3de), [Stride](https://github.com/stride3d/stride) | Godot covers most games. Unreal's lighting and its tools for huge worlds are missing. |

## CAD, engineering and making

| Paid tool | Status | Try first | Licence | Runs on | Others | Note |
| --- | --- | --- | --- | --- | --- | --- |
| **AutoCAD** | New, unproven | [Open CAD Studio](https://github.com/HakanSeven12/OpenCADStudio) (new) | GPL-3.0 | Mac, Windows, Linux, Android, Web browser | [CADCraft](https://github.com/storytold/cadcraft) (new), [FreeCAD](https://github.com/FreeCAD/FreeCAD), [LibreCAD](https://github.com/LibreCAD/LibreCAD), [QCAD](https://github.com/qcad/qcad) | Open CAD Studio reads and writes DWG. It is less than a year old. |
| **SolidWorks and Fusion** | Exists, falls short | [FreeCAD](https://github.com/FreeCAD/FreeCAD) | LGPL-2.1 | Mac, Windows, Linux | [SolidCraft](https://github.com/tangency-labs/solidcraft) (new), [OpenSCAD](https://github.com/openscad/openscad), [Chili3D](https://github.com/xiangechen/chili3d), [SolveSpace](https://github.com/solvespace/solvespace), [Dune 3D](https://github.com/dune3d/dune3d) | FreeCAD covers the ground. Rounding an edge can fail or crash it, because of the geometry engine underneath. ([source](https://github.com/FreeCAD/FreeCAD-documentation/blob/main/wiki/PartDesign_Fillet.md)) |
| **Revit** | New, unproven | [BIMCraft](https://github.com/IPedrax/BIMCraft) (new) | Apache-2.0 | Mac, Windows, Linux | [ConstructCraft](https://github.com/francisreboucas/constructcraft) (new), [FreeCAD](https://github.com/FreeCAD/FreeCAD), [Pascal Editor](https://github.com/pascalorg/editor), [Bonsai (IfcOpenShell)](https://github.com/IfcOpenShell/IfcOpenShell) |  |
| **SketchUp Pro** | New, unproven | [IngeTrazo](https://github.com/ingelibre/ingetrazo) (new) | GPL-3.0 | Mac, Windows, Linux | [SketchCraft](https://github.com/jasonsutter87/sketchcraft) (new), [FreeCAD](https://github.com/FreeCAD/FreeCAD), [Pascal Editor](https://github.com/pascalorg/editor), [Blender](https://github.com/blender/blender) | IngeTrazo opens SketchUp files. It is a few months old. |
| **Rhino** | New, unproven | [Serpentine3D](https://github.com/chisomobanzi/Serpentine3D) (new) | MIT | Mac, Windows, Linux | [FreeCAD](https://github.com/FreeCAD/FreeCAD), [Blender](https://github.com/blender/blender) |  |
| **Simplify3D** | Exists | [OrcaSlicer](https://github.com/OrcaSlicer/OrcaSlicer) | AGPL-3.0 | Mac, Windows, Linux | [PrusaSlicer](https://github.com/prusa3d/PrusaSlicer) |  |
| **Mastercam** | Missing: partly covered | [FreeCAD](https://github.com/FreeCAD/FreeCAD) | LGPL-2.1 | Mac, Windows, Linux | [Kiri:Moto](https://github.com/GridSpace/grid-apps) | Simple milling works in FreeCAD. Five-axis work and proven machine output are missing. |
| **LightBurn** | Exists | [MeerK40t](https://github.com/meerk40t/meerk40t) | MIT | Mac, Windows, Linux | [Rayforge](https://github.com/rayforge-org/rayforge) |  |
| **Wilcom EmbroideryStudio** | Exists | [Ink/Stitch](https://github.com/inkstitch/inkstitch) | GPL-3.0 | Mac, Windows, Linux |  |  |
| **Ansys, Abaqus and COMSOL** | New, unproven | [FieldCraft](https://github.com/tangency-labs/fieldcraft) (new) | Apache-2.0 | Mac, Windows, Linux, Web browser | [OpenFOAM](https://github.com/OpenFOAM/OpenFOAM-dev), [Elmer FEM](https://github.com/ElmerCSC/elmerfem), [CalculiX](https://github.com/Dhondtguido/CalculiX) |  |
| **Bluebeam Revu** | New, unproven | [Open PDF Studio](https://github.com/OpenAEC-Foundation/open-pdf-studio) (new) | LGPL-3.0 | Mac, Windows, Linux, Android, Web browser |  |  |
| **Cricut Design Space and Silhouette Studio** | New, unproven | [StencilCraft](https://github.com/storytold/stencilcraft) (new) | Apache-2.0 | Mac, Windows, Linux | [Inkscape](https://gitlab.com/inkscape/inkscape), [Inkscape-Silhouette](https://github.com/fablabnbg/inkscape-silhouette) |  |
| **Ignition and WinCC** | Exists | [FUXA](https://github.com/frangoteam/FUXA) | MIT | Web browser |  |  |
| **TIA Portal and CODESYS** | Missing: partly covered | [Beremiz](https://github.com/beremiz/beremiz) | GPL-3.0 | Windows, Linux | [OpenPLC Editor](https://github.com/Autonomy-Logic/openplc-editor) | They program their own controllers, not Siemens or Rockwell ones. |
| **Aspen HYSYS** | Exists | [DWSIM](https://github.com/DanWBR/dwsim11) | GPL-3.0 | Mac, Windows, Linux |  |  |
| **ETABS and STAAD.Pro** | Missing: partly covered | [PyNite](https://github.com/JWock82/Pynite) | MIT | Mac, Windows, Linux | [CalculiX](https://github.com/Dhondtguido/CalculiX) | The maths exists. Building codes and a friendly app do not. |
| **Gerber AccuMark** | Exists | [Seamly2D](https://github.com/FashionFreedom/Seamly2D) | GPL-3.0 | Mac, Windows, Linux |  |  |
| **Planner 5D and RoomSketcher** | New, unproven | [openPlan3D](https://github.com/laanlabs/openPlan3D) (new) | MIT | Web browser | [3D New Era](https://github.com/3dneweraai/3d-new-era-ai) (new), [NeonPlan3D](https://github.com/Mastershort/neonplan3d) (new) |  |
| **Vectorworks Landmark and Realtime Landscaping** | New, unproven | [Open Garden Planner](https://github.com/cofade/open-garden-planner) (new) | GPL-3.0 | Windows |  | It is for home gardens, and only for Windows. |

## Factories and quality

| Paid tool | Status | Try first | Licence | Runs on | Others | Note |
| --- | --- | --- | --- | --- | --- | --- |
| **Primavera P6** | Exists | [LibrePlan](https://github.com/LibrePlan/libreplan) | AGPL-3.0 | Web browser | [OpenProject](https://github.com/opf/openproject), [GanttProject](https://github.com/bardsoftware/ganttproject) |  |
| **SolidWorks PDM and Windchill** | New, unproven | [EasyPDM](https://github.com/pawelcel/EasyPDM) (new) | MIT | Windows, Linux, Web browser | [OdooPLM](https://github.com/OmniaGit/odooplm), [DocDokuPLM](https://github.com/docdoku/docdoku-plm) (stopped) | EasyPDM works with SolidWorks and FreeCAD and is a few months old. DocDokuPLM did more and stopped in 2021. |
| **Plex and Tulip** | New, unproven | [Carbon](https://github.com/crbnos/carbon) (paid parts) | AGPL-3.0 | Web browser | [OpenMES](https://github.com/Mes-Open/OpenMes) (new) | Carbon runs planning, the shop floor and quality, with some paid parts. OpenMES is open throughout and new. |
| **MasterControl and Greenlight Guru** | Exists, short of people | [OpenQMS.net](https://github.com/C-realize/OpenQMS) (quiet) | AGPL-3.0 | Web browser | [Carbon](https://github.com/crbnos/carbon) (paid parts) |  |
| **UpKeep and Fiix** | Missing: paid parts only | [Atlas CMMS](https://github.com/Grashjs/cmms) (paid parts) | AGPL-3.0 | iOS, Android, Web browser |  | Atlas CMMS has web and phone apps. Its advanced features need a paid key. |
| **IBM DOORS and Jama** | Exists | [StrictDoc](https://github.com/strictdoc-project/strictdoc) | Apache-2.0 | Mac, Windows, Linux | [Doorstop](https://github.com/doorstop-dev/doorstop) |  |
| **Enterprise Architect and Cameo** | Exists | [Gaphor](https://github.com/gaphor/gaphor) | Apache-2.0 | Mac, Windows, Linux | [Capella](https://github.com/eclipse-capella/capella), [SysON](https://github.com/eclipse-syson/syson) |  |
| **AnyLogic and FlexSim** | Exists | [JaamSim](https://github.com/jaamsim/jaamsim) | Apache-2.0 | Mac, Windows, Linux | [Mesa](https://github.com/mesa/mesa), [NetLogo](https://github.com/NetLogo/NetLogo), [GAMA](https://github.com/gama-platform/gama), [salabim](https://github.com/salabim/salabim) (quiet) |  |
| **Geomagic Design X** | New, unproven | [mesh2cad](https://github.com/emirmrkaljevic/mesh2cad) (new) | MIT | Mac, Windows, Linux | [FreeCAD](https://github.com/FreeCAD/FreeCAD), [CloudCompare](https://github.com/CloudCompare/CloudCompare), [Detessellate](https://github.com/DesignWeaver3D/Detessellate) | Turns a 3D scan back into an editable CAD part. mesh2cad finds simple shapes only. |
| **PolyWorks and GOM Inspect** | Missing: partly covered | [CloudCompare](https://github.com/CloudCompare/CloudCompare) | GPL-2.0 | Mac, Windows, Linux |  | Comparing a scan with a drawing works. Tolerances and inspection reports do not. |
| **Moldflow** | Missing: partly covered |  |  |  | [openInjMoldSim](https://github.com/krebeljk/openInjMoldSim) (stopped) | The one project stopped in 2021. Its authors call it too awkward for normal industrial use. ([source](https://github.com/krebeljk/openInjMoldSim)) |
| **Zemax and CODE V** | Exists | [Optiland](https://github.com/optiland/optiland) | MIT | Mac, Windows, Linux |  |  |
| **Civil 3D** | Missing: partly covered | [FreeCAD](https://github.com/FreeCAD/FreeCAD) | LGPL-2.1 | Mac, Windows, Linux | [CorridorRoad](https://github.com/ganadara135/CorridorRoad) (new) | CorridorRoad is one person's young add-on for FreeCAD. Roads, drains, earthworks and plans in one tool are missing. |
| **AGi32** | Missing: partly covered | [Radiance](https://github.com/LBNL-ETA/Radiance) | Radiance Software License 2.0 | Mac, Windows, Linux |  | The light calculation is covered. An app that a lighting planner can use is missing. |
| **Carrier HAP and IES VE** | Exists | [OpenStudio](https://github.com/NatLabRockies/OpenStudio) | BSD | Mac, Windows, Linux | [EnergyPlus](https://github.com/NatLabRockies/EnergyPlus) |  |
| **SigmaNEST** | Exists | [Deepnest](https://github.com/deepnest-next/deepnest) | MIT | Mac, Windows, Linux | [Nestbolt](https://github.com/skulitom/Nestbolt) (new) |  |
| **Cabinet Vision** | New, unproven | [dowel-craft](https://github.com/shoman4eg/dowelcraft) (new) | MIT | Mac, Windows, Linux | [Morti](https://github.com/torusservices/morti-app) (new) |  |
| **BarTender and NiceLabel** | Exists | [gLabels](https://github.com/j-evins/glabels-qt) | GPL-3.0 | Windows, Linux | [ZPLab](https://github.com/u8array/ZPLab) (new) |  |
| **i1Profiler** | Exists | [DisplayCAL](https://github.com/eoyilmaz/displaycal-py3) | GPL-3.0 | Mac, Windows, Linux |  |  |
| **ONYX and Caldera** | Missing |  |  |  |  | Driving a large printer: colour, tiling, cut lines and ink use. |
| **SimaPro and LCA for Experts** | Exists | [openLCA](https://github.com/GreenDelta/olca-app) | MPL-2.0 | Mac, Windows, Linux |  |  |
| **Manhattan and Blue Yonder** | Exists | [OpenBoxes](https://github.com/openboxes/openboxes) | EPL-1.0 | Web browser | [GreaterWMS](https://github.com/GreaterWMS/GreaterWMS) (quiet) |  |

## Video

| Paid tool | Status | Try first | Licence | Runs on | Others | Note |
| --- | --- | --- | --- | --- | --- | --- |
| **Adobe Premiere Pro** | Exists, falls short | [Shotcut](https://github.com/mltframework/shotcut) | GPL-3.0 | Mac, Windows, Linux | [Kdenlive](https://github.com/KDE/kdenlive), [FilmCraft](https://github.com/storytold/filmcraft) (new), [Olive](https://github.com/olive-editor/olive) (stopped) | Colour deeper than 8 bits, and playback on the graphics card throughout, are still on Kdenlive's plan. ([source](https://kdenlive.org/roadmap/)) |
| **Adobe After Effects** | New, unproven | [EffectCraft](https://github.com/storytold/effectcraft) (new) | Apache-2.0 | Mac, Windows, Linux, Web browser | [Blender](https://github.com/blender/blender), [Natron](https://github.com/NatronGitHub/Natron), [Synfig](https://github.com/synfig/synfig), [Friction](https://github.com/friction2d/friction), [Beutl](https://github.com/b-editor/beutl) |  |
| **CapCut Pro** | New, unproven | [OpenReel Video](https://github.com/Augani/openreel-video) (new) | MIT | Mac, Windows, Linux, iOS, Android, Web browser | [OpenCut](https://github.com/OpenCut-app/OpenCut), [Concat](https://github.com/jub0t/Concat) (new), [Shotcut](https://github.com/mltframework/shotcut), [Kdenlive](https://github.com/KDE/kdenlive) | OpenReel does captions and recording. OpenCut is being rewritten. Phone apps are missing. |
| **Descript** | Missing: partly covered | [TalkCut](https://github.com/iamspyder/talkcut) (quiet, new) | MIT | Mac, Windows, Linux | [Rescript](https://github.com/wassgha/rescript) (not open source, new), [Pireel](https://github.com/pireel/pireel) (new), [audapolis](https://github.com/bugbakery/audapolis) (quiet), [CutScript](https://github.com/DataAnts-AI/CutScript) (quiet, new) | TalkCut is months old. Rescript forbids business use. |
| **Camtasia** | New, unproven | [OpenReel Video](https://github.com/Augani/openreel-video) (new) | MIT | Mac, Windows, Linux, iOS, Android, Web browser | [OBS Studio](https://github.com/obsproject/obs-studio), [Screenity](https://github.com/alyssaxuu/screenity), [OpenScreen](https://github.com/getopenscreen/openscreen), [Kdenlive](https://github.com/KDE/kdenlive), [ScreenArc](https://github.com/tamnguyenvan/screenarc) |  |
| **Screen Studio** | Exists | [OpenScreen](https://github.com/getopenscreen/openscreen) | MIT | Mac, Windows, Linux | [Cap](https://github.com/CapSoftware/Cap) |  |
| **Riverside** | New, unproven | [Tapry](https://github.com/tapry/tapry) (new) | AGPL-3.0 | Web browser | [VDO.Ninja](https://github.com/steveseguin/vdo.ninja), [Ennuicastr](https://github.com/ennuicastr/ennuicastr) (quiet) | Tapry records each guest on their own machine. One person has built it in weeks. |
| **Wirecast and vMix** | Exists | [OBS Studio](https://github.com/obsproject/obs-studio) | GPL-2.0 | Mac, Windows, Linux |  |  |
| **StreamYard** | New, unproven | [CastDeck Local](https://github.com/aloproducao2/castdeck-local) (new) | AGPL-3.0 | Mac, Windows, Linux, Android | [streamFree](https://github.com/iamvinbas/streamFree) (new), [OBS Studio](https://github.com/obsproject/obs-studio), [Owncast](https://github.com/owncast/owncast), [VDO.Ninja](https://github.com/steveseguin/vdo.ninja) | Both invite guests by link and stream to several sites at once, from your own computer. They are months old. |
| **Nuke** | Exists, falls short | [Natron](https://github.com/NatronGitHub/Natron) | GPL-2.0 | Mac, Windows, Linux | [Blender](https://github.com/blender/blender) | Natron is being worked on again, but its last release was in 2022. ([source](https://natrongithub.github.io/)) |
| **Toon Boom Harmony** | Exists | [OpenToonz](https://github.com/opentoonz/opentoonz) | BSD | Mac, Windows, Linux | [AniCraft](https://github.com/storytold/anicraft) (new), [Synfig](https://github.com/synfig/synfig) |  |
| **Topaz Video** | Exists | [REAL Video Enhancer](https://github.com/TNTwise/REAL-Video-Enhancer) | AGPL-3.0 | Mac, Windows, Linux | [Video2X](https://github.com/k4yt3x/video2x) (quiet), [QualityScaler](https://github.com/Djdefrag/QualityScaler) |  |
| **Runway and Kling** | Exists | [ComfyUI](https://github.com/Comfy-Org/ComfyUI) | GPL-3.0 | Mac, Windows, Linux |  | The app is open. Each video model has its own licence. |
| **Synthesia and HeyGen** | Missing: partly covered | [VoiceStudio](https://github.com/debpalash/VoiceStudio) (new) | AGPL-3.0 | Mac, Windows, Linux, iOS, Android | [Duix Avatar](https://github.com/duixcom/Duix-Avatar) (not open source, quiet) | The best-known project limits what you may do with it. |
| **Frame.io** | Exists | [Clapshot](https://github.com/elonen/clapshot) | GPL-2.0 | Web browser |  |  |
| **ShotGrid and ftrack** | Exists | [Kitsu](https://github.com/cgwire/kitsu) | AGPL-3.0 | Web browser |  |  |
| **StudioBinder and Movie Magic** | New, unproven | [Open Shot Designer](https://github.com/koosoli/OpenShotDesigner) (new) | GPL-3.0 | Web browser | [Story Architect](https://github.com/story-apps/starc) |  |
| **Storyboard Pro** | Missing: partly covered |  |  |  | [Storyboarder](https://github.com/wonderunit/storyboarder) (not open source, stopped) | Storyboarder is loved, stopped, and not open: nobody may charge for it. |
| **Dragonframe** | Exists | [Eagle Animation](https://github.com/brick-a-brack/eagle-animation) | GPL-3.0 | Mac, Windows, Linux, Android, Web browser | [Tahoma2D](https://github.com/tahoma2d/tahoma2d) |  |
| **Resolume and MadMapper** | New, unproven | [Phosphor VJ](https://github.com/gworkshopapps/phosphor) (new) | GPL-3.0 | Mac, Windows, Linux | [MapMap](https://github.com/mapmapteam/mapmap), [Splash](https://gitlab.com/splashmapper/splash) | Phosphor VJ mixes live and fits the picture to a building. It is months old. |
| **TouchDesigner** | Exists | [TiXL](https://github.com/tixl3d/tixl) | MIT | Mac, Windows, Linux | [cables](https://github.com/cables-gl/cables), [ossia score](https://github.com/ossia/score) |  |
| **grandMA and Lightkey** | Exists | [QLC+](https://github.com/mcallegari/qlcplus) | Apache-2.0 | Mac, Windows, Linux |  |  |
| **Vizrt and XPression** | Exists | [CasparCG](https://github.com/CasparCG/server) | GPL-3.0 | Windows, Linux | [SPX](https://github.com/TuomoKu/SPX-GC) |  |
| **Wowza** | Exists | [SRS](https://github.com/ossrs/srs) | MIT | Mac, Windows, Linux | [MediaMTX](https://github.com/bluenviron/mediamtx), [OvenMediaEngine](https://github.com/OvenMediaLabs/OvenMediaEngine) |  |
| **EZTitles** | Exists | [Subtitle Edit](https://github.com/SubtitleEdit/subtitleedit) | MIT | Mac, Windows, Linux | [Aegisub](https://github.com/TypesettingTools/Aegisub) |  |
| **Milestone and Blue Iris** | Exists | [Frigate](https://github.com/blakeblackshear/frigate) | MIT | Web browser | [ZoneMinder](https://github.com/ZoneMinder/zoneminder) |  |
| **Teleprompter Premium and PromptSmart** | Exists | [QPrompt](https://github.com/Cuperino/QPrompt-Teleprompter) | GPL-3.0 | Mac, Windows, Linux, Android |  |  |
| **Stagetimer** | Exists | [Ontime](https://github.com/cpvalente/ontime) | GPL-3.0 | Mac, Windows, Linux, Web browser |  |  |
| **dslrBooth** | Exists | [photobooth-app](https://github.com/photobooth-app/photobooth-app) | MIT | Windows, Linux, Web browser |  |  |
| **Capture and WYSIWYG** | Missing: partly covered | [BlenderDMX](https://github.com/open-stage/blender-dmx) | GPL-3.0 | Mac, Windows, Linux |  | It works inside Blender. Libraries of real lamps and paperwork for the crew are thinner. |

## Music and audio

| Paid tool | Status | Try first | Licence | Runs on | Others | Note |
| --- | --- | --- | --- | --- | --- | --- |
| **Pro Tools** | Exists | [Ardour](https://github.com/Ardour/ardour) | GPL-2.0 | Mac, Windows, Linux | [SoundCraft](https://github.com/storytold/soundcraft) (new), [Zrythm](https://github.com/zrythm/zrythm) |  |
| **Ableton Live** | New, unproven | [Nota](https://github.com/nota-daw/nota) (new) | AGPL-3.0 | Mac, Windows, Linux | [LMMS](https://github.com/LMMS/lmms), [Ardour](https://github.com/Ardour/ardour), [Bespoke Synth](https://github.com/BespokeSynth/BespokeSynth), [Zrythm](https://github.com/zrythm/zrythm) | Nota launches clips and scenes. It is a few months old. |
| **FL Studio** | Exists, falls short | [LMMS](https://github.com/LMMS/lmms) | GPL-2.0 | Mac, Windows, Linux | [LoopCraft](https://github.com/storytold/loopcraft) (new), [Zrythm](https://github.com/zrythm/zrythm) | The last finished LMMS is from 2020. Recording sound is new in the test version. ([source](https://lmms.io/news)) |
| **Adobe Audition** | Exists | [Audacity](https://github.com/audacity/audacity) | GPL-3.0 | Mac, Windows, Linux | [Ardour](https://github.com/Ardour/ardour) |  |
| **iZotope RX** | Missing: partly covered | [Audacity](https://github.com/audacity/audacity) | GPL-3.0 | Mac, Windows, Linux | [DeepFilterNet](https://github.com/Rikorose/DeepFilterNet) (quiet) | Repairing damaged recordings has no clean tool. |
| **Serum** | Exists | [Surge XT](https://github.com/surge-synthesizer/surge) | GPL-3.0 | Mac, Windows, Linux | [Vital](https://github.com/mtytel/vital) (stopped) |  |
| **Kontakt** | Missing: partly covered | [HISE](https://github.com/christophhart/HISE) | GPL-3.0 | Mac, Windows, Linux | [sfizz](https://github.com/sfztools/sfizz), [Floe](https://github.com/floe-audio/Floe) | Good samplers exist. None opens the libraries people already own. |
| **Serato and rekordbox** | Exists | [Mixxx](https://github.com/mixxxdj/mixxx) | GPL-2.0 | Mac, Windows, Linux |  |  |
| **Sibelius** | Exists | [MuseScore Studio](https://github.com/musescore/MuseScore) | GPL-3.0 | Mac, Windows, Linux |  |  |
| **Guitar Pro** | Exists | [TuxGuitar](https://github.com/helge17/tuxguitar) | LGPL-2.1 | Mac, Windows, Linux, Android | [MuseScore Studio](https://github.com/musescore/MuseScore) |  |
| **QLab** | New, unproven | [Inkue](https://github.com/FonograF/Inkue) (new) | GPL-3.0 | Mac, Windows, Linux | [Linux Show Player](https://github.com/FrancescoCeruti/linux-show-player), [LivePlay](https://github.com/tdoukinitsas/liveplay), [Deckboy](https://github.com/Utopian-Academy/Deckboy) (new) |  |
| **ProPresenter** | Exists | [FreeShow](https://github.com/ChurchApps/FreeShow) | GPL-3.0 | Mac, Windows, Linux | [OpenLP](https://gitlab.com/openlp/openlp) |  |
| **ElevenLabs** | New, unproven | [VoiceStudio](https://github.com/debpalash/VoiceStudio) (new) | AGPL-3.0 | Mac, Windows, Linux, iOS, Android | [Chatterbox](https://github.com/resemble-ai/chatterbox), [Piper](https://github.com/OHF-Voice/piper1-gpl) |  |
| **Suno and Udio** | Exists | [ACE-Step](https://github.com/ACE-Music/ACE-Step-1.5) | MIT | Mac, Windows, Linux |  |  |
| **Melodyne and Auto-Tune** | New, unproven | [PitchNet](https://github.com/SessionLoops/PitchNet) (new) | AGPL-3.0 | Mac, Windows, Linux | [OpenTune](https://github.com/YuFeng926/OpenTune) (new) | PitchNet moves single notes, chords included. It is less than a year old. |
| **FabFilter and Waves** | Exists | [LSP Plugins](https://github.com/lsp-plugins/lsp-plugins) | LGPL-3.0 | Mac, Windows, Linux | [Airwindows](https://github.com/airwindows/airwindows) |  |
| **Superior Drummer** | Missing: partly covered | [DrumCraker](https://github.com/Wamphyre/DrumCraker) | MIT | Mac, Windows, Linux |  | The player works. Large, well-recorded free drum kits are what is missing. |
| **Simply Piano and Yousician** | New, unproven | [Orfeo](https://github.com/Squarebow/Orfeo) (new) | GPL-3.0 | Mac, Windows, Linux | [MuseScore Studio](https://github.com/musescore/MuseScore) |  |
| **Loopback and SoundSource** | Exists | [Background Music](https://github.com/kyleneideck/BackgroundMusic) | GPL-2.0 | Mac | [BlackHole](https://github.com/ExistentialAudio/BlackHole), [FineTune](https://github.com/ronitsingh10/FineTune) (new) |  |
| **Voicemod** | Exists | [VCClient](https://github.com/w-okada/voice-changer) | MIT | Mac, Windows, Linux | [AVoc](https://github.com/develOseven/avoc) (quiet) |  |
| **Krisp** | New, unproven | [NoNoise Mac](https://github.com/ivalsaraj/NoNoise-Mac) (new) | MIT | Mac | [Getsu](https://github.com/skttr87/getsu) (paid parts, new), [Noise suppression for voice](https://github.com/werman/noise-suppression-for-voice), [DeepFilterNet](https://github.com/Rikorose/DeepFilterNet) (quiet), [Lull](https://github.com/psanders/lull) (quiet, new), [NoiseTorch](https://github.com/noisetorch/NoiseTorch) (stopped) | NoNoise Mac is for Macs with Apple silicon, Getsu for Windows. Both are months old. Getsu installs VB-CABLE, a free driver that is closed source. |
| **Kemper and Neural DSP** | Exists | [Neural Amp Modeler](https://github.com/sdatkinson/NeuralAmpModelerPlugin) | MIT | Mac, Windows, Linux | [AIDA-X](https://github.com/AidaDSP/AIDA-X), [Guitarix](https://github.com/brummer10/guitarix) |  |
| **WideOrbit and other radio station software** | Exists | [AzuraCast](https://github.com/AzuraCast/AzuraCast) | AGPL-3.0 | Web browser | [LibreTime](https://github.com/libretime/libretime), [Rivendell](https://github.com/ElvishArtisan/rivendell) |  |

## Developer tools

| Paid tool | Status | Try first | Licence | Runs on | Others | Note |
| --- | --- | --- | --- | --- | --- | --- |
| **GitHub Team** | Exists | [Gitea](https://github.com/go-gitea/gitea) | MIT | Web browser | [Forgejo](https://codeberg.org/forgejo/forgejo), [GitLab](https://gitlab.com/gitlab-org/gitlab) (paid parts) |  |
| **GitHub Copilot** | Exists | [Cline](https://github.com/cline/cline) | Apache-2.0 | Mac, Windows, Linux | [Continue](https://github.com/continuedev/continue), [Tabby](https://github.com/TabbyML/tabby) (paid parts, stopped) | The tools are open. The model you connect may not be. |
| **Cursor** | Exists | [Zed](https://github.com/zed-industries/zed) | GPL-3.0-or-later | Mac, Windows, Linux | [Cline](https://github.com/cline/cline), [Continue](https://github.com/continuedev/continue), [VSCodium](https://github.com/VSCodium/vscodium) | The editor is open. The model you connect may not be. |
| **Terminal coding agents** | Exists | [OpenCode](https://github.com/anomalyco/opencode) | MIT | Mac, Windows, Linux | [Goose](https://github.com/aaif-goose/goose), [Aider](https://github.com/Aider-AI/aider) | The tools are open. The model you connect may not be. |
| **JetBrains IDEs** | Exists | [VSCodium](https://github.com/VSCodium/vscodium) | MIT | Mac, Windows, Linux | [IntelliJ IDEA Open Source](https://github.com/JetBrains/intellij-community), [Zed](https://github.com/zed-industries/zed) |  |
| **Sublime Text** | Exists | [Zed](https://github.com/zed-industries/zed) | GPL-3.0-or-later | Mac, Windows, Linux | [VSCodium](https://github.com/VSCodium/vscodium) |  |
| **Postman** | Exists | [Hoppscotch](https://github.com/hoppscotch/hoppscotch) | MIT | Mac, Windows, Linux, Web browser | [Bruno](https://github.com/usebruno/bruno), [Insomnia](https://github.com/Kong/insomnia), [Yaak](https://github.com/mountain-loop/yaak) |  |
| **Docker Desktop** | Exists | [Podman Desktop](https://github.com/podman-desktop/podman-desktop) | Apache-2.0 | Mac, Windows, Linux | [Rancher Desktop](https://github.com/rancher-sandbox/rancher-desktop), [Colima](https://github.com/abiosoft/colima) |  |
| **TablePlus and DataGrip** | Exists | [DBeaver Community](https://github.com/dbeaver/dbeaver) | Apache-2.0 | Mac, Windows, Linux | [DbGate](https://github.com/dbgate/dbgate), [Beekeeper Studio](https://github.com/beekeeper-studio/beekeeper-studio) (paid parts) |  |
| **GitKraken and Tower** | Exists | [SourceGit](https://github.com/sourcegit-org/sourcegit) | MIT | Mac, Windows, Linux | [lazygit](https://github.com/jesseduffield/lazygit), [GitButler](https://github.com/gitbutlerapp/gitbutler) (not open source) |  |
| **TestRail** | Exists | [Kiwi TCMS](https://github.com/kiwitcms/kiwitcms) | GPL-2.0 | Web browser |  |  |
| **BrowserStack** | Missing: partly covered | [Playwright](https://github.com/microsoft/playwright) | Apache-2.0 | Mac, Windows, Linux | [Selenium](https://github.com/SeleniumHQ/selenium), [DeviceFarmer STF](https://github.com/DeviceFarmer/stf), [GADS](https://github.com/shamanec/GADS) (paid parts) | Browsers are covered. Real phones need hardware. |
| **GitBook and ReadMe** | Exists | [Docusaurus](https://github.com/meta/docusaurus) | MIT | Mac, Windows, Linux | [BookStack](https://github.com/BookStackApp/BookStack) |  |
| **Retool** | Exists | [Appsmith](https://github.com/appsmithorg/appsmith) | Apache-2.0 | Web browser | [Lowcoder](https://github.com/lowcoder-org/lowcoder), [ToolJet](https://github.com/ToolJet/ToolJet) (paid parts), [Budibase](https://github.com/Budibase/budibase) (paid parts) |  |
| **Apigee and Kong Enterprise** | Exists | [Apache APISIX](https://github.com/apache/apisix) | Apache-2.0 | Linux |  |  |
| **Termius and MobaXterm** | Exists | [Tabby Terminal](https://github.com/Eugeny/tabby) | MIT | Mac, Windows, Linux, Web browser | [electerm](https://github.com/electerm/electerm) |  |
| **Charles and Proxyman** | Exists | [mitmproxy](https://github.com/mitmproxy/mitmproxy) | MIT | Mac, Windows, Linux |  |  |
| **Beyond Compare** | Exists | [WinMerge](https://github.com/WinMerge/winmerge) | GPL-2.0 | Windows | [Meld](https://github.com/GNOME/meld) |  |
| **Transmit** | Exists | [Cyberduck](https://github.com/iterate-ch/cyberduck) | GPL-3.0 | Mac, Windows, Linux |  |  |
| **dbdiagram and erwin** | Exists | [drawDB](https://github.com/drawdb-io/drawdb) | AGPL-3.0 | Web browser | [ChartDB](https://github.com/chartdb/chartdb) |  |
| **Perforce Helix Core** | New, unproven | [Lore](https://github.com/EpicGames/lore) (new) | MIT | Mac, Windows, Linux | [Git LFS](https://github.com/git-lfs/git-lfs), [Oxen](https://github.com/Oxen-AI/Oxen) | Lore comes from Epic Games and is a few months old. |
| **CodeRabbit** | Exists | [PR-Agent](https://github.com/The-PR-Agent/pr-agent) | MIT | Mac, Windows, Linux |  | The tool is open. The model you connect may not be. |
| **LoadRunner** | Exists | [k6](https://github.com/grafana/k6) | AGPL-3.0 | Mac, Windows, Linux | [Locust](https://github.com/locustio/locust), [Apache JMeter](https://github.com/apache/jmeter) |  |
| **Percy and Applitools** | Exists | [Visual Regression Tracker](https://github.com/Visual-Regression-Tracker/Visual-Regression-Tracker) | Apache-2.0 | Web browser |  |  |
| **axe DevTools Pro** | Exists | [Accessibility Insights](https://github.com/microsoft/accessibility-insights-web) | MIT | Web browser | [IBM Equal Access Checker](https://github.com/IBMa/equal-access), [axe-core](https://github.com/dequelabs/axe-core), [Pa11y](https://github.com/pa11y/pa11y) | Accessibility Insights has the guided manual tests that axe charges for. |
| **Siteimprove and axe Monitor** | Exists | [Equalify](https://github.com/EqualifyEverything/equalify) | AGPL-3.0 | Web browser | [Pa11y Dashboard](https://github.com/pa11y/pa11y-dashboard), [Oobee](https://github.com/GovTechSG/oobee) | This is about accessibility. Equalify needs an Amazon Web Services account. Siteimprove also checks links, spelling and search ranking. |
| **Crowdin and Lokalise** | Exists | [Weblate](https://github.com/WeblateOrg/weblate) | GPL-3.0 | Web browser | [Pontoon](https://github.com/mozilla/pontoon), [Tolgee](https://github.com/tolgee/tolgee-platform) (paid parts) |  |
| **MadCap Flare and RoboHelp** | Missing: partly covered | [Docusaurus](https://github.com/meta/docusaurus) | MIT | Mac, Windows, Linux | [DITA Open Toolkit](https://github.com/dita-ot/dita-ot) | Publishing one text in many forms works. The editor a technical writer needs is missing. |
| **NVIDIA CUDA** | Missing: partly covered | [ZLUDA](https://github.com/vosen/ZLUDA) | Apache-2.0 | Windows, Linux | [AdaptiveCpp](https://github.com/AdaptiveCpp/AdaptiveCpp) | ZLUDA runs programs made for CUDA on other chips. Not every program works yet. ([source](https://github.com/vosen/ZLUDA)) |

## Hosting, data and operations

| Paid tool | Status | Try first | Licence | Runs on | Others | Note |
| --- | --- | --- | --- | --- | --- | --- |
| **Vercel, Netlify and Heroku** | Exists | [Coolify](https://github.com/coollabsio/coolify) | Apache-2.0 | Web browser | [Dokku](https://github.com/dokku/dokku), [Dokploy](https://github.com/Dokploy/dokploy) (paid parts) |  |
| **Firebase** | Exists | [Supabase](https://github.com/supabase/supabase) | Apache-2.0 | Web browser | [PocketBase](https://github.com/pocketbase/pocketbase), [Appwrite](https://github.com/appwrite/appwrite) |  |
| **Auth0 and Clerk** | Exists | [Keycloak](https://github.com/keycloak/keycloak) | Apache-2.0 | Web browser | [ZITADEL](https://github.com/zitadel/zitadel), [Logto](https://github.com/logto-io/logto), [Better Auth](https://github.com/better-auth/better-auth) |  |
| **Okta** | Exists | [Keycloak](https://github.com/keycloak/keycloak) | Apache-2.0 | Web browser | [authentik](https://github.com/goauthentik/authentik) (paid parts), [ZITADEL](https://github.com/zitadel/zitadel) |  |
| **Algolia** | Exists | [Typesense](https://github.com/typesense/typesense) | GPL-3.0 | Mac, Linux | [Meilisearch](https://github.com/meilisearch/meilisearch) (paid parts), [OpenSearch](https://github.com/opensearch-project/OpenSearch) |  |
| **Datadog and New Relic** | Exists | [OpenObserve](https://github.com/openobserve/openobserve) | AGPL-3.0 | Web browser | [SigNoz](https://github.com/SigNoz/signoz) (paid parts), [Grafana](https://github.com/grafana/grafana), [Netdata](https://github.com/netdata/netdata) (paid parts) |  |
| **Splunk** | Exists | [OpenSearch](https://github.com/opensearch-project/OpenSearch) | Apache-2.0 | Windows, Linux | [OpenObserve](https://github.com/openobserve/openobserve), [Wazuh](https://github.com/wazuh/wazuh), [Graylog](https://github.com/Graylog2/graylog2-server) (not open source) |  |
| **Sentry** | Exists | [GlitchTip](https://gitlab.com/glitchtip/glitchtip-backend) | MIT | Web browser | [Sentry](https://github.com/getsentry/sentry) (not open source) |  |
| **PagerDuty** | Exists | [GoAlert](https://github.com/target/goalert) | Apache-2.0 | Web browser |  |  |
| **LaunchDarkly** | Exists | [Unleash](https://github.com/Unleash/unleash) | AGPL-3.0 | Web browser | [Flagsmith](https://github.com/Flagsmith/flagsmith), [GrowthBook](https://github.com/growthbook/growthbook) (paid parts) |  |
| **CircleCI** | Exists | [Jenkins](https://github.com/jenkinsci/jenkins) | MIT | Web browser | [Woodpecker CI](https://github.com/woodpecker-ci/woodpecker) |  |
| **JFrog Artifactory** | New, unproven | [Artifact Keeper](https://github.com/artifact-keeper/artifact-keeper) (new) | MIT | Web browser | [Harbor](https://github.com/goharbor/harbor), [Forgejo](https://codeberg.org/forgejo/forgejo), [Reposilite](https://github.com/dzikoysk/reposilite), [Pulp](https://github.com/pulp/pulpcore) |  |
| **SonarQube Server** | Exists | [SonarQube Community](https://github.com/SonarSource/sonarqube) | LGPL-3.0 | Web browser | [Semgrep](https://github.com/semgrep/semgrep), [SonarQube Community Branch Plugin](https://github.com/mc1arke/sonarqube-community-branch-plugin) | The free edition checks one branch. The branch plugin adds the rest. |
| **Snyk** | Exists | [Trivy](https://github.com/aquasecurity/trivy) | Apache-2.0 | Mac, Windows, Linux | [Semgrep](https://github.com/semgrep/semgrep) |  |
| **HCP Terraform** | Exists | [Terrakube](https://github.com/terrakube-io/terrakube) | Apache-2.0 | Web browser | [OpenTofu](https://github.com/opentofu/opentofu) |  |
| **HashiCorp Vault Enterprise** | Exists | [OpenBao](https://github.com/openbao/openbao) | MPL-2.0 | Mac, Windows, Linux, Web browser | [Infisical](https://github.com/Infisical/infisical) (paid parts) |  |
| **Doppler** | Exists | [Keyshade](https://github.com/keyshade-xyz/keyshade) | MIT | Mac, Windows, Linux, Web browser | [Infisical](https://github.com/Infisical/infisical) (paid parts), [OpenBao](https://github.com/openbao/openbao) |  |
| **ngrok** | Exists | [frp](https://github.com/fatedier/frp) | Apache-2.0 | Mac, Windows, Linux | [zrok](https://github.com/openziti/zrok), [Pangolin](https://github.com/fosrl/pangolin) (paid parts) |  |
| **Fivetran** | Missing: partly covered | [dlt](https://github.com/dlt-hub/dlt) | Apache-2.0 | Mac, Windows, Linux | [Airbyte](https://github.com/airbytehq/airbyte) (not open source), [Meltano](https://github.com/meltano/meltano), [Duckle](https://github.com/slothflowlabs/duckle) (new) | Moving the data works. Hundreds of maintained connectors are the hard part. |
| **Snowflake** | Exists | [ClickHouse](https://github.com/ClickHouse/ClickHouse) | Apache-2.0 | Mac, Linux | [DuckDB](https://github.com/duckdb/duckdb) |  |
| **Oracle Database and SQL Server** | Exists | [PostgreSQL](https://github.com/postgres/postgres) | PostgreSQL | Mac, Windows, Linux |  |  |
| **Redis Enterprise** | Exists | [Valkey](https://github.com/valkey-io/valkey) | BSD-3-Clause | Mac, Linux |  |  |
| **Cloudinary** | Exists | [Openinary](https://github.com/openinary/openinary) | AGPL-3.0 | Web browser | [imgproxy](https://github.com/imgproxy/imgproxy), [Thumbor](https://github.com/thumbor/thumbor) |  |
| **Zapier and Make** | Missing: paid parts only | [Activepieces](https://github.com/activepieces/activepieces) (paid parts) | MIT | Web browser | [n8n](https://github.com/n8n-io/n8n) (not open source), [Huginn](https://github.com/huginn/huginn), [Node-RED](https://github.com/node-red/node-red), [Sim](https://github.com/simstudioai/sim) (paid parts), [Windmill](https://github.com/windmill-labs/windmill) (paid parts), [Automatisch](https://github.com/automatisch/automatisch) (paid parts, quiet) | Node-RED is open throughout but made for technical people. Activepieces is easy, with paid parts. |
| **UiPath and Power Automate** | Exists, short of people | [OpenRPA](https://github.com/open-rpa/openrpa) (quiet) | MPL-2.0 | Windows | [Robot Framework](https://github.com/robotframework/robotframework), [OpenAdapt](https://github.com/OpenAdaptAI/OpenAdapt) | OpenRPA has slowed down. OpenAdapt records what you do and replays it. |
| **Confluent Cloud** | Exists | [Apache Kafka](https://github.com/apache/kafka) | Apache-2.0 | Mac, Windows, Linux |  |  |
| **MongoDB Atlas** | Exists | [DocumentDB](https://github.com/documentdb/documentdb) | MIT | Linux | [FerretDB](https://github.com/FerretDB/FerretDB) (quiet) |  |
| **Red Hat OpenShift** | Exists | [Rancher](https://github.com/rancher/rancher) | Apache-2.0 | Web browser |  |  |
| **Control-M and Astronomer** | Exists | [Apache Airflow](https://github.com/apache/airflow) | Apache-2.0 | Web browser |  |  |
| **Alteryx** | Exists | [Orange](https://github.com/biolab/orange3) | GPL-3.0 | Mac, Windows, Linux | [Apache Hop](https://github.com/apache/hop) |  |
| **Crystal Reports** | Exists | [Eclipse BIRT](https://github.com/eclipse-birt/birt) | EPL-2.0 | Mac, Windows, Linux, Web browser |  |  |
| **PRTG and SolarWinds** | Exists | [Zabbix](https://github.com/zabbix/zabbix) | AGPL-3.0 | Web browser | [LibreNMS](https://github.com/librenms/librenms) |  |
| **Pingdom and Monitor.io (Cronitor)** | Exists | [Uptime Kuma](https://github.com/louislam/uptime-kuma) | MIT | Web browser | [Gatus](https://github.com/TwiN/gatus), [Healthchecks](https://github.com/healthchecks/healthchecks) |  |
| **Infoblox and Device42** | Exists | [NetBox](https://github.com/netbox-community/netbox) | Apache-2.0 | Web browser |  |  |
| **Collibra and Alation** | Exists | [OpenMetadata](https://github.com/open-metadata/OpenMetadata) | Apache-2.0 | Web browser | [DataHub](https://github.com/datahub-project/datahub) |  |
| **Hex and Deepnote** | Exists | [marimo](https://github.com/marimo-team/marimo) | Apache-2.0 | Mac, Windows, Linux, Web browser |  |  |
| **Amazon S3** | Exists | [RustFS](https://github.com/rustfs/rustfs) | Apache-2.0 | Mac, Windows, Linux | [SeaweedFS](https://github.com/seaweedfs/seaweedfs), [Ceph](https://github.com/ceph/ceph), [Garage](https://git.deuxfleurs.fr/Deuxfleurs/garage) | MinIO was the usual answer. Its owners closed the repository in 2026. ([source](https://github.com/minio/minio)) |
| **Databricks** | Exists | [Apache Spark](https://github.com/apache/spark) | Apache-2.0 | Mac, Windows, Linux | [Trino](https://github.com/trinodb/trino), [Apache Iceberg](https://github.com/apache/iceberg), [Delta Lake](https://github.com/delta-io/delta), [Feast](https://github.com/feast-dev/feast), [Unity Catalog](https://github.com/unitycatalog/unitycatalog) |  |
| **dbt Cloud** | Exists | [dbt Core](https://github.com/dbt-labs/dbt) | Apache-2.0 | Mac, Windows, Linux | [SQLMesh](https://github.com/SQLMesh/sqlmesh) |  |
| **Informatica and Talend** | Exists | [Apache NiFi](https://github.com/apache/nifi) | Apache-2.0 | Web browser | [Apache Hop](https://github.com/apache/hop), [Kestra](https://github.com/kestra-io/kestra), [Airbyte](https://github.com/airbytehq/airbyte) (not open source) |  |
| **Elastic Cloud** | Exists | [OpenSearch](https://github.com/opensearch-project/OpenSearch) | Apache-2.0 | Windows, Linux |  |  |
| **Neo4j Enterprise** | Exists | [Dgraph](https://github.com/dgraph-io/dgraph) | Apache-2.0 | Linux | [JanusGraph](https://github.com/JanusGraph/janusgraph), [Apache AGE](https://github.com/apache/age), [Neo4j](https://github.com/neo4j/neo4j), [NebulaGraph](https://github.com/vesoft-inc/nebula) (quiet) |  |
| **InfluxDB Cloud and kdb+** | Exists | [VictoriaMetrics](https://github.com/VictoriaMetrics/VictoriaMetrics) | Apache-2.0 | Mac, Windows, Linux | [QuestDB](https://github.com/questdb/questdb), [TimescaleDB](https://github.com/timescale/timescaledb) (paid parts) |  |
| **PlanetScale and Google Spanner** | Exists | [TiDB](https://github.com/pingcap/tidb) | Apache-2.0 | Mac, Linux | [Vitess](https://github.com/vitessio/vitess), [YugabyteDB](https://github.com/yugabyte/yugabyte-db) (not open source) |  |
| **Monte Carlo and Bigeye** | Exists | [Great Expectations](https://github.com/fivetran/great_expectations) | Apache-2.0 | Mac, Windows, Linux | [Elementary](https://github.com/elementary-data/elementary) |  |
| **Tableau Prep and Trifacta** | Exists | [OpenRefine](https://github.com/OpenRefine/OpenRefine) | BSD-3-Clause | Mac, Windows, Linux |  |  |
| **IBM Spectrum LSF and PBS** | Exists | [Slurm](https://github.com/SchedMD/slurm) | GPL-2.0 | Linux |  |  |
| **F5 BIG-IP and NetScaler** | Exists | [HAProxy](https://github.com/haproxy/haproxy) | GPL-2.0 | Linux |  |  |
| **AWS IoT and Blynk** | Exists | [OpenRemote](https://github.com/openremote/core) | AGPL-3.0 | Web browser | [ESPHome](https://github.com/esphome/esphome), [Mosquitto](https://github.com/eclipse-mosquitto/mosquitto), [Magistrala](https://github.com/absmach/magistrala) |  |
| **Ericsson and Nokia mobile networks** | Exists | [Open5GS](https://github.com/open5gs/open5gs) | AGPL-3.0 | Linux | [free5GC](https://github.com/free5gc/free5gc), [OCUDU](https://gitlab.com/ocudu/ocudu) | Open5GS is the core and OCUDU the radio side. A network for a whole country needs far more. |

## AI tools

| Paid tool | Status | Try first | Licence | Runs on | Others | Note |
| --- | --- | --- | --- | --- | --- | --- |
| **ChatGPT Business** | Exists | [AnythingLLM](https://github.com/Mintplex-Labs/anything-llm) | MIT | Mac, Windows, Linux, Android, Web browser | [LibreChat](https://github.com/LibreChat-AI/LibreChat), [Open WebUI](https://github.com/open-webui/open-webui) (not open source), [Jan](https://github.com/janhq/jan) | The app is open. The model you connect may not be. |
| **Perplexity Pro** | Exists | [Vane (was Perplexica)](https://github.com/ItzCrazyKns/Vane) | MIT | Web browser |  |  |
| **Lovable and Bolt** | Exists | [bolt.diy](https://github.com/stackblitz-labs/bolt.diy) | MIT | Mac, Windows, Linux, Web browser | [Dyad](https://github.com/dyad-sh/dyad) (paid parts) |  |
| **Otter and Fireflies** | Exists, falls short | [Meetily](https://github.com/Zackriya-Solutions/meetily) | MIT | Mac, Windows, Linux | [Anarlog (was Hyprnote)](https://github.com/fastrepl/anarlog) (paid parts), [whisper.cpp](https://github.com/ggml-org/whisper.cpp), [Scriberr](https://github.com/rishikanthc/Scriberr) | Meetily can't tell who is speaking. Anarlog, formerly Hyprnote, can, and keeps some features paid. ([source](https://github.com/Zackriya-Solutions/meetily/issues/226)) |
| **LangSmith** | Exists | [Opik](https://github.com/comet-ml/opik) | Apache-2.0 | Web browser | [Langfuse](https://github.com/langfuse/langfuse) (paid parts) |  |
| **Glean** | Exists | [Fess](https://github.com/codelibs/fess) | Apache-2.0 | Web browser | [Xyne](https://github.com/xynehq/xyne), [Onyx](https://github.com/onyx-dot-app/onyx) (paid parts) |  |
| **Pinecone** | Exists | [Qdrant](https://github.com/qdrant/qdrant) | Apache-2.0 | Mac, Windows, Linux | [Weaviate](https://github.com/weaviate/weaviate) |  |
| **Weights & Biases** | Exists | [MLflow](https://github.com/mlflow/mlflow) | Apache-2.0 | Mac, Windows, Linux, Web browser |  |  |
| **Rev and Trint** | Exists | [Buzz](https://github.com/chidiwilliams/buzz) | MIT | Mac, Windows, Linux | [Vibe](https://github.com/thewh1teagle/vibe) |  |
| **Dragon and Wispr Flow** | Exists | [Handy](https://github.com/cjpais/Handy) | MIT | Mac, Windows, Linux |  |  |
| **Vapi and Retell** | Exists | [Dograh](https://github.com/dograh-hq/dograh) | BSD-2-Clause | Web browser | [Pipecat](https://github.com/pipecat-ai/pipecat), [LiveKit Agents](https://github.com/livekit/agents) |  |
| **Gemini Notebook (NotebookLM)** | Exists | [Open Notebook](https://github.com/lfnovo/open-notebook) | MIT | Web browser | [SurfSense](https://github.com/MODSetter/SurfSense) |  |
| **Character.AI** | Exists | [SillyTavern](https://github.com/SillyTavern/SillyTavern) | AGPL-3.0 | Mac, Windows, Linux, Web browser |  | The app is open. The model you connect may not be. |
| **Labelbox** | Exists | [Label Studio](https://github.com/HumanSignal/label-studio) | Apache-2.0 | Web browser | [CVAT](https://github.com/cvat-ai/cvat) |  |

## Sales, finance and running a business

| Paid tool | Status | Try first | Licence | Runs on | Others | Note |
| --- | --- | --- | --- | --- | --- | --- |
| **Salesforce** | Exists | [SuiteCRM](https://github.com/SuiteCRM/SuiteCRM) | AGPL-3.0 | Web browser | [EspoCRM](https://github.com/espocrm/espocrm), [Frappe CRM](https://github.com/frappe/crm), [Twenty](https://github.com/twentyhq/twenty) (paid parts) |  |
| **Pipedrive** | Exists | [Krayin CRM](https://github.com/krayin/laravel-crm) | MIT | Web browser | [Frappe CRM](https://github.com/frappe/crm), [EspoCRM](https://github.com/espocrm/espocrm), [Atomic CRM](https://github.com/marmelab/atomic-crm), [Twenty](https://github.com/twentyhq/twenty) (paid parts) |  |
| **NetSuite and SAP Business One** | Exists | [Odoo Community](https://github.com/odoo/odoo) | LGPL-3.0 | Web browser | [ERPNext](https://github.com/frappe/erpnext), [Dolibarr](https://github.com/Dolibarr/dolibarr) |  |
| **QuickBooks and Xero** | Missing: partly covered | [ERPNext](https://github.com/frappe/erpnext) | GPL-3.0 | Web browser | [Aureus ERP](https://github.com/aureuserp/aureuserp), [GnuCash](https://github.com/Gnucash/gnucash), [Haben](https://github.com/Speicherstadt/haben) (new), [dubbl](https://github.com/dubbl-org/dubbl) (new), [Frappe Books](https://github.com/frappe/books) (stopped), [Bigcapital](https://github.com/bigcapitalhq/bigcapital) (paid parts), [Akaunting](https://github.com/akaunting/akaunting) (not open source) | The bookkeeping exists. Bank feeds and each country's tax filing do not. |
| **FreshBooks** | Exists | [InvoiceShelf](https://github.com/InvoiceShelf/InvoiceShelf) | AGPL-3.0 | Web browser | [Invoice Ninja](https://github.com/invoiceninja/invoiceninja) (not open source) |  |
| **Chargebee and Stripe Billing** | Exists | [Lago](https://github.com/getlago/lago) | AGPL-3.0 | Web browser | [Kill Bill](https://github.com/killbill/killbill) |  |
| **Shopify** | Exists | [Bagisto](https://github.com/bagisto/bagisto) | MIT | Web browser | [Saleor](https://github.com/saleor/saleor), [WooCommerce](https://github.com/woocommerce/woocommerce), [Medusa](https://github.com/medusajs/medusa) (paid parts) |  |
| **Square and Lightspeed** | Exists, falls short | [Open Source POS](https://github.com/opensourcepos/opensourcepos) | MIT | Web browser | [Odoo Community](https://github.com/odoo/odoo), [ERPNext](https://github.com/frappe/erpnext) | Open Source Point of Sale isn't connected to card machines. You type in that a card was used. ([source](https://github.com/opensourcepos/opensourcepos/issues/4456)) |
| **Toast** | New, unproven | [Openfront Restaurant](https://github.com/openshiporg/openfront-restaurant) | MIT | Web browser | [FloCafe](https://github.com/FreeOpenSourcePOS/FloCafe) (new), [Open Source POS](https://github.com/opensourcepos/opensourcepos), [TastyIgniter](https://github.com/tastyigniter/TastyIgniter), [URY](https://github.com/ury-erp/ury) | Both do orders and kitchen screens. Card terminals are missing. |
| **Tableau and Power BI** | Exists | [Apache Superset](https://github.com/apache/superset) | Apache-2.0 | Web browser | [Metabase](https://github.com/metabase/metabase) (paid parts), [Redash](https://github.com/getredash/redash), [Lightdash](https://github.com/lightdash/lightdash) (paid parts) |  |
| **Gusto and ADP** | Missing: partly covered | [Frappe HR](https://github.com/frappe/hrms) | GPL-3.0 | iOS, Android, Web browser | [Horilla HR](https://github.com/horilla/horilla-hr), [Payroll Engine](https://github.com/Payroll-Engine/PayrollEngine) | Payroll rules differ in every country and must be kept current. |
| **BambooHR** | Exists | [Frappe HR](https://github.com/frappe/hrms) | GPL-3.0 | iOS, Android, Web browser | [OrangeHRM](https://github.com/orangehrm/orangehrm) |  |
| **Greenhouse and Lever** | New, unproven | [OpenATS](https://github.com/chamals3n4/OpenATS) (new) | Apache-2.0 | Web browser | [Frappe HR](https://github.com/frappe/hrms), [Horilla HR](https://github.com/horilla/horilla-hr), [OpenCATS](https://github.com/opencats/OpenCATS) | OpenATS covers the whole hiring flow. It is a small project under a year old. |
| **Expensify** | Missing: partly covered | [TaxHacker](https://github.com/vas3k/TaxHacker) | MIT | Web browser | [ERPNext](https://github.com/frappe/erpnext), [Frappe HR](https://github.com/frappe/hrms), [Receipt Wrangler](https://github.com/Receipt-Wrangler/receipt-wrangler), [ExpenseStuff](https://github.com/JoshuaStorm1017/expensestuff) (quiet, new) | Approval and reading a receipt each exist, in two projects. Neither has a phone app. |
| **ServiceNow and Freshservice** | Exists | [GLPI](https://github.com/glpi-project/glpi) | GPL-3.0 | Web browser | [iTop](https://github.com/Combodo/iTop) |  |
| **Asset Panda** | Exists | [Snipe-IT](https://github.com/grokability/snipe-it) | AGPL-3.0 | Web browser |  |  |
| **DocSend** | Exists | [Coneshare](https://github.com/coneshare/coneshare) | MIT | Web browser | [Papermark](https://github.com/papermark/papermark) (paid parts) | Share a document, see who read which page. |
| **Carta** | Exists, short of people |  |  |  | [Captable](https://github.com/captableinc/captable) (stopped) | Captable is archived. Its last change was in September 2024. |
| **Procore** | New, unproven | [OpenConstructionERP](https://github.com/datadrivenconstruction/OpenConstructionERP) (new) | AGPL-3.0 | Mac, Windows, Linux, Web browser | [Openfront Construction](https://github.com/openshiporg/openfront-construction) (new), [OpenProject](https://github.com/opf/openproject) | It has drawings, defects and a site diary. It is less than a year old. |
| **AppFolio and Buildium** | New, unproven | [OpenProperty](https://github.com/clawnify/OpenProperty) (new) | MIT | Web browser | [HaVeWa](https://github.com/fgilde/hausverwaltung) (new), [Condo](https://github.com/open-condo-software/condo), [MicroRealEstate](https://github.com/microrealestate/microrealestate) (not open source) | OpenProperty tracks rent, leases and repairs. HaVeWa follows German rental law. |
| **Mindbody and Fresha** | New, unproven | [Openfront Gym](https://github.com/openshiporg/openfront-gym) | MIT | Web browser | [Openfront Salon](https://github.com/openshiporg/openfront-salon), [Pronto](https://github.com/SGrappelli/pronto) (new), [Studio OS](https://github.com/Booyaka101/studio-os) (new), [Easy!Appointments](https://github.com/alextselegidis/easyappointments), [Gymie](https://github.com/lubusIN/gymie), [OpenSalon](https://github.com/clawnify/OpenSalon) (new) | Several young projects aim at all of it, for gyms, studios and salons. |
| **Gong** | New, unproven | [Playcall](https://github.com/Dphenomenal101/playcall) (new) | MIT | Web browser | [whisper.cpp](https://github.com/ggml-org/whisper.cpp), [Meetily](https://github.com/Zackriya-Solutions/meetily) | Playcall scores uploaded calls. It is one person's young project. |
| **Vanta and Drata** | Exists | [Comp AI](https://github.com/trycompai/comp) | AGPL-3.0 | Mac, Windows, Linux, Web browser | [Probo](https://github.com/getprobo/probo), [CISO Assistant](https://github.com/intuitem/ciso-assistant-community) (paid parts) | The software exists. The audit still costs money. |
| **Spreedly** | Exists | [Hyperswitch](https://github.com/juspay/hyperswitch) | Apache-2.0 | Web browser |  |  |
| **Cloudbeds and Opera** | Exists | [QloApps](https://github.com/Qloapps/QloApps) | OSL-3.0 | Web browser | [Openfront Hotel](https://github.com/openshiporg/openfront-hotel) |  |
| **Sortly and Fishbowl** | Exists | [InvenTree](https://github.com/inventree/InvenTree) | MIT | iOS, Android, Web browser | [HomeBox](https://github.com/sysadminsmedia/homebox) |  |
| **ShipStation** | Missing: partly covered |  |  |  | [Karrio](https://github.com/karrioapi/karrio) (paid parts, stopped) | Karrio was paused by its owners in 2026. |
| **Samsara and Geotab** | Exists | [Traccar](https://github.com/traccar/traccar) | Apache-2.0 | iOS, Android, Web browser |  |  |
| **Onfleet** | Exists | [Fleetbase](https://github.com/fleetbase/fleetbase) | AGPL-3.0 | iOS, Android, Web browser |  |  |
| **Planning Center** | Exists | [ChurchCRM](https://github.com/ChurchCRM/CRM) | MIT | Web browser |  |  |
| **Blackbaud and Wild Apricot** | Exists | [CiviCRM](https://github.com/civicrm/civicrm-core) | AGPL-3.0 | Web browser |  |  |
| **Clio** | New, unproven | [Openfront Law Firm](https://github.com/openshiporg/openfront-law-firm) (new) | MIT | Web browser | [j-lawyer.org](https://github.com/jlawyerorg/j-lawyer-org) | Openfront Law Firm is months old. j-lawyer is made for German law firms. |
| **Lattice and Culture Amp** | Missing: partly covered | [Frappe HR](https://github.com/frappe/hrms) | GPL-3.0 | iOS, Android, Web browser |  | Reviews and goals are covered. Staff surveys with results to compare are not. |
| **Bill.com and Coupa** | New, unproven | [Payvy](https://github.com/VisiOffice/Payvy) (new) | AGPL-3.0 | Web browser | [Odoo Community](https://github.com/odoo/odoo), [ERPNext](https://github.com/frappe/erpnext) | Payvy reads bills, gets them approved and pays them through one American bank. It calls itself early. |
| **Anaplan and Workday Adaptive Planning** | Missing |  |  |  |  | Planning a budget across teams, with versions and what-if cases. Companies use spreadsheets instead. |
| **Avalara and TaxJar** | Missing: partly covered | [OpenSalesTax](https://github.com/ejosterberg/open-sales-tax) (new) | Apache-2.0 | Mac, Windows, Linux |  | OpenSalesTax works out US rates. Filing the returns, and other countries, are missing. |
| **Gainsight** | Missing |  |  |  |  | Watching how customers use a product, and warning before they leave. |
| **Smile.io and LoyaltyLion** | Missing: partly covered | [Stampee](https://github.com/danlim26/stampee) (new) | MIT | Web browser | [RefRef](https://github.com/amicalhq/refref) (quiet) | Stamp cards and referrals exist. Points across a shop and its website do not. |
| **PartnerStack and Rewardful** | Exists | [Refferq](https://github.com/Refferq/Refferq) | MIT | Web browser | [RefRef](https://github.com/amicalhq/refref) (quiet) |  |
| **Outreach and Apollo** | New, unproven | [Sellbird](https://github.com/ethanplusai/sellbird) (new) | AGPL-3.0 | Mac, Windows, Linux | [Warmbly](https://github.com/warmbly/warmbly) (new), [OpenGTM](https://github.com/debpalash/OpenGTM) (new) | Sellbird finds leads and writes to them. It is less than a year old. The contact data still comes from a provider. |
| **Clay** | New, unproven | [OpenGTM](https://github.com/debpalash/OpenGTM) (new) | AGPL-3.0 | Mac, Windows, Linux, Android, Web browser | [TexAu](https://github.com/texauhq/texau) (quiet, new) | Both are new. The company data behind them is still bought. |
| **OneTrust** | Missing: partly covered | [Probo](https://github.com/getprobo/probo) | MIT | Web browser | [PIA](https://github.com/LINCnil/pia), [Klaro](https://github.com/kiprotect/klaro) (stopped), [CISO Assistant](https://github.com/intuitem/ciso-assistant-community) (paid parts) | Impact checks, policies and cookie banners exist separately. A map of all personal data, and handling people's requests for theirs, are missing. |
| **Ironclad** | New, unproven | [draftLegal](https://github.com/AniketTati/draft-legal) (new) | AGPL-3.0 | Web browser | [Aakd](https://github.com/aaked-app/aakd) (new), [Documenso](https://github.com/documenso/documenso) (paid parts) |  |
| **Genesys and Five9** | Exists | [GOautodial](https://github.com/goautodial/v4.0) | AGPL | Web browser | [Unpod](https://github.com/unpod-ai/unpod) (new), [Chatwoot](https://github.com/chatwoot/chatwoot) (paid parts) |  |
| **RingCentral and 3CX** | Exists | [FusionPBX](https://github.com/fusionpbx/fusionpbx) | MPL-1.1 | Web browser | [MikoPBX](https://github.com/mikopbx/Core), [FreePBX](https://github.com/FreePBX/framework) | The phone system is open. The lines still come from a carrier. |
| **Akeneo and Salsify** | Exists | [UnoPim](https://github.com/unopim/unopim) | MIT | Web browser | [AtroPIM](https://github.com/atrocore/atropim), [Pimcore](https://github.com/pimcore/pimcore) (not open source) |  |
| **Skedda and Robin** | Exists | [MRBS](https://github.com/meeting-room-booking-system/mrbs-code) | GPL-2.0 | Web browser |  |  |
| **NAVEX and whistleblowing lines** | Exists | [GlobaLeaks](https://github.com/globaleaks/globaleaks-whistleblowing-software) | AGPL-3.0 | Web browser |  |  |
| **Relativity and Logikcull** | Exists | [FreeEed](https://github.com/shmsoft/FreeEed) | Apache-2.0 | Mac, Windows, Linux | [Datashare](https://github.com/ICIJ/datashare) |  |
| **Mambu** | Exists | [Apache Fineract](https://github.com/apache/fineract) | Apache-2.0 | Linux |  |  |
| **Bloomberg Terminal** | Missing: partly covered | [OpenBB](https://github.com/openbq-org/OpenBB) | Apache-2.0 | Mac, Windows, Linux | [Fincept Terminal](https://github.com/Fincept-Corporation/FinceptTerminal) | The software exists. The live prices and the network of traders are what people pay for. |
| **TradingView** | New, unproven | [DegenView](https://github.com/degenview/degenview) (new) | GPL-3.0 | Mac, Windows, Linux | [OpenAlgo](https://github.com/marketcalls/openalgo) | DegenView runs Pine Script on your own computer. It is a few months old. |
| **RevenueCat** | New, unproven | [openpurr](https://github.com/openpurr/openpurr) (new) | Apache-2.0 | Web browser | [RevenueDot](https://github.com/revenuedot/revenuedot) (paid parts, new), [Wildberry](https://github.com/ProjWildBerry/wildberry) (stopped) | Both are months old. RevenueDot keeps some features paid. |
| **Sharetribe and Mirakl** | Exists | [Mercur](https://github.com/mercurjs/mercur) | MIT | Web browser |  |  |
| **Persefoni and Watershed** | New, unproven | [CarbonInk](https://github.com/lxzxl/carbonink) (new) | MIT | Mac, Windows | [openLCA](https://github.com/GreenDelta/olca-app) |  |
| **ChargePoint and other charging networks** | Exists | [SteVe](https://github.com/steve-community/steve) | GPL-3.0 | Web browser | [CitrineOS](https://github.com/citrineos/citrineos-core), [EVerest](https://github.com/EVerest/EVerest) |  |

## Clinics, trades and local businesses

| Paid tool | Status | Try first | Licence | Runs on | Others | Note |
| --- | --- | --- | --- | --- | --- | --- |
| **Dentrix and Eaglesoft** | New, unproven | [OpenDentist](https://github.com/clawnify/OpenDentist) (new) | MIT | Web browser | [Openfront Dental](https://github.com/openshiporg/openfront-dental) (new), [DentalPin](https://github.com/dentalpin/dentalpin) (not open source, new) | Two projects from this year aim at all of it. DentalPin's licence limits business use. |
| **ezyVet and Cornerstone** | New, unproven | [OpenVPM](https://github.com/evangauer/openvpm) (new) | AGPL-3.0 | Web browser | [Openfront Vet Clinic](https://github.com/openshiporg/openfront-vet-clinic) (new) |  |
| **PioneerRx** | New, unproven | [Openfront Pharmacy](https://github.com/openshiporg/openfront-pharmacy) (new) | MIT | Web browser | [DRXStore](https://github.com/psvim/drxstore) (new) | Prescriptions and stock are covered by a young project. Electronic prescriptions and claims to insurers aren't connected. |
| **ServiceTitan and Jobber** | New, unproven | [OpenFieldService](https://github.com/clawnify/OpenFieldService) (new) | MIT | Web browser | [Crewtavo](https://github.com/jviars/crewtavo) (new), [Openfront Home Services](https://github.com/openshiporg/openfront-home-services) (new), [Odoo field service modules](https://github.com/OCA/field-service), [KodLyft FSM](https://github.com/kodlyft/fsm) (new) | Three young projects aim at all of it. |
| **Tekmetric and Mitchell 1** | New, unproven | [Openfront Auto Repair](https://github.com/openshiporg/openfront-auto-repair) (new) | MIT | Web browser | [Pronto](https://github.com/SGrappelli/pronto) (new), [Torqvoice](https://github.com/Torqvoice/torqvoice) (not open source, new) | Openfront Auto Repair is weeks old. Torqvoice's licence stops others from offering it as a service. |
| **OpenTable and Resy** | New, unproven | [OpenResto](https://github.com/karanshukla/openresto) (new) | MIT | Web browser | [Easy!Appointments](https://github.com/alextselegidis/easyappointments), [TastyIgniter](https://github.com/tastyigniter/TastyIgniter), [KitchenAsty](https://github.com/mighty840/kitchenasty) (new) | OpenResto takes the booking. Diners still find restaurants through the big sites. |
| **Deputy and When I Work** | Exists | [Klacks](https://github.com/HeribertG/Klacks.Api) | AGPL-3.0 | Windows, Linux, Web browser | [Frappe HR](https://github.com/frappe/hrms), [Shiftplanner](https://github.com/bpalme/shiftplanner) (new) |  |
| **Brightwheel and Procare** | Missing |  |  |  |  | Running a nursery: check-in, daily news for parents, staff numbers and billing. Only student projects turned up. |
| **TeamSnap and SportsEngine** | New, unproven | [OpenSport](https://github.com/TheRealPress1/opensport) (new) | MIT | Web browser | [Admidio](https://github.com/Admidio/admidio), [Zuluru](https://github.com/Zuluru/Zuluru3), [MudClub](https://github.com/iangullo/mudclub) | OpenSport is from this year and holds one team per installation. |
| **HoneyBook and Dubsado** | New, unproven | [Clientra](https://github.com/redmonkin/core-client-hub) (new) | AGPL-3.0 | Web browser | [Unsubbed Clients](https://github.com/unsubbed/clients) (quiet, new), [Documenso](https://github.com/documenso/documenso) (paid parts), [Invoice Ninja](https://github.com/invoiceninja/invoiceninja) (not open source), [Atrium](https://github.com/Vibra-Labs/Atrium) (not open source, new) | Clientra joins clients, contracts and invoices, and is less than a year old. |
| **Pixieset and Pic-Time** | Exists | [PicPeak](https://github.com/PicPeak/picpeak) | MIT | Web browser |  |  |
| **Envoy** | Missing: partly covered | [Visitas](https://github.com/djsincla/visitas) (new) | Apache-2.0 | Web browser |  | Visitas signs visitors in on a tablet and is made for small workshops. |
| **Submittable and Fluxx** | Exists | [Hypha](https://github.com/HyphaApp/hypha) | BSD-3-Clause | Web browser | [pretalx](https://github.com/pretalx/pretalx) |  |
| **NationBuilder** | Missing: partly covered | [CiviCRM](https://github.com/civicrm/civicrm-core) | AGPL-3.0 | Web browser | [activist](https://github.com/activist-org/activist) | Supporters, donations and mailings are covered. Door-to-door lists and voter files are not. |
| **Aurora Solar and PVsyst** | Missing: partly covered | [System Advisor Model](https://github.com/NatLabRockies/SAM) | BSD-3-Clause | Mac, Windows, Linux |  | Working out the yield is covered. Laying panels out on a roof and making the quote are not. |
| **PlanSwift and Xactimate** | New, unproven | [OpenTakeoff](https://github.com/Kentucky-ai/opentakeoff) (new) | AGPL-3.0 | Mac, Windows, Linux | [Bidwright](https://github.com/braedonsaunders/bidwright) (new) |  |
| **Hy-Tek Meet Manager** | Exists, short of people | [SwimClubMeet](https://github.com/Artanemus/SCM_SwimClubMeet-R) (quiet) | GPL-3.0 | Windows |  |  |
| **Diligent and BoardEffect** | Missing: partly covered | [OpenSlides](https://github.com/OpenSlides/OpenSlides) | MIT | Web browser |  | Agendas, motions and votes are covered. Private board papers with notes and signatures are not. |
| **Climate FieldView** | Missing: partly covered | [farmOS](https://github.com/farmOS/farmOS) | GPL-2.0 | Web browser | [AgOpenGPS](https://github.com/AgOpenGPS-Official/AgOpenGPS), [Ekylibre](https://github.com/ekylibre/ekylibre), [Tania](https://github.com/usetania/tania-core) (quiet) | Records and tractor guidance exist separately. Yield maps from the harvester are missing. |
| **Dominion and ES&S voting machines** | Exists | [VotingWorks](https://github.com/votingworks/vxsuite) | GPL-3.0 | Its own device |  |  |
| **SeeClickFix** | Exists | [FixMyStreet](https://github.com/mysociety/fixmystreet) | AGPL-3.0 | Web browser |  |  |
| **EngagementHQ and Go Vocal** | Exists | [Decidim](https://github.com/decidim/decidim) | AGPL-3.0 | Web browser | [CONSUL Democracy](https://github.com/consuldemocracy/consuldemocracy) |  |
| **Swiftly and other bus information** | Exists | [OneBusAway](https://github.com/OneBusAway/onebusaway-application-modules) | Apache-2.0 | iOS, Android, Web browser | [OpenTripPlanner](https://github.com/opentripplanner/OpenTripPlanner) |  |
| **Tyler and Motorola emergency dispatch** | Exists | [Resgrid](https://github.com/Resgrid/Core) | Apache-2.0 | iOS, Android, Web browser |  |  |
| **PastPerfect and TMS** | Exists | [Omeka S](https://github.com/omeka/omeka-s) | GPL-3.0 | Web browser | [CollectiveAccess](https://github.com/collectiveaccess/providence) |  |
| **Preservica** | Exists | [Archivematica](https://github.com/artefactual/archivematica) | AGPL-3.0 | Web browser | [AtoM](https://github.com/artefactual/atom) |  |

## Schools and learning

| Paid tool | Status | Try first | Licence | Runs on | Others | Note |
| --- | --- | --- | --- | --- | --- | --- |
| **Blackboard** | Exists | [Moodle](https://github.com/moodle/moodle) | GPL-3.0 | iOS, Android, Web browser | [Canvas LMS](https://github.com/instructure/canvas-lms) |  |
| **Teachable and Kajabi** | Exists | [Frappe Learning](https://github.com/frappe/lms) | AGPL-3.0 | Web browser | [CourseLit](https://github.com/codelitdev/courselit), [Moodle](https://github.com/moodle/moodle) |  |
| **Duolingo Max** | New, unproven | [FreeLingo](https://github.com/artcc/freelingo) (new) | AGPL-3.0 | iOS, Web browser | [Anki](https://github.com/ankitects/anki), [LinguaCafe](https://github.com/simjanos-dev/LinguaCafe), [LibreLingo](https://github.com/kantord/LibreLingo) (stopped) | FreeLingo writes its lessons with AI. Nobody has checked how well they teach. |
| **Kahoot!** | Exists | [ClassQuiz](https://github.com/mawoka-myblock/ClassQuiz) | MPL-2.0 | Web browser |  |  |
| **PowerSchool** | Exists | [Gibbon](https://github.com/GibbonEdu/core) | GPL-3.0 | Web browser |  |  |
| **Ex Libris Alma** | Exists | [Koha](https://github.com/Koha-Community/Koha) | GPL-3.0 | Web browser |  |  |
| **Articulate 360** | New, unproven | [CourseCraft](https://github.com/ad1-kamath/coursecraft) (new) | Apache-2.0 | Mac, Windows, Linux | [Lumi](https://github.com/Lumieducation/Lumi), [eXeLearning](https://github.com/exelearning/exelearning), [Xerte Online Toolkits](https://github.com/thexerteproject/xerteonlinetoolkits), [Adapt Authoring](https://github.com/adaptlearning/adapt_authoring) (quiet) | CourseCraft has slides, layers and triggers, and calls itself early. |
| **Turnitin** | Missing: partly covered | [Noplag Engine](https://github.com/NoplagLabs/noplag-engine) (quiet, new) | Apache-2.0 | Mac, Windows, Linux |  | Comparing papers you already have works. Turnitin's strength is its archive of everyone else's. |
| **Gradescope** | Missing: partly covered | [Submitty](https://github.com/Submitty/Submitty) | BSD-3-Clause | Web browser |  | Marking code and exams is covered. Grouping the same answers to mark them once is not. |
| **ClassDojo and Seesaw** | Missing |  |  |  |  | Children's work, praise and messages to parents, made for young classes. |
| **Nearpod and Edpuzzle** | Missing: partly covered | [Claper](https://github.com/ClaperCo/Claper) | AGPL-3.0 | Web browser | [Lumi](https://github.com/Lumieducation/Lumi) | Lumi puts questions into videos and slides. Running the lesson live, and seeing who is stuck, is missing. |
| **LanSchool and NetSupport School** | Exists | [Veyon](https://github.com/veyon/veyon) | GPL-2.0 | Windows, Linux |  |  |
| **Respondus LockDown Browser** | Exists | [Safe Exam Browser](https://github.com/SafeExamBrowser/seb-win-refactoring) | MPL-2.0 | Mac, Windows, iOS |  |  |
| **SMART Notebook** | Exists | [OpenBoard](https://github.com/OpenBoard-org/OpenBoard) | GPL-3.0 | Mac, Windows, Linux |  |  |
| **Proloquo2Go** | Exists | [Cboard](https://github.com/cboard-org/cboard) | GPL-3.0 | Windows, iOS, Android, Web browser |  |  |
| **Tynker and CodeMonkey** | Exists | [Snap](https://github.com/jmoenig/Snap) | AGPL-3.0 | Web browser | [Scratch](https://github.com/scratchfoundation/scratch-editor), [MakeCode](https://github.com/microsoft/pxt-microbit) |  |
| **MyLab Math, ALEKS and WebAssign** | Exists | [Numbas](https://github.com/numbas/Numbas) | Apache-2.0 | Web browser | [WeBWorK](https://github.com/openwebwork/webwork2), [IMathAS](https://github.com/drlippman/IMathAS) |  |
| **IXL and Edmentum** | Missing: partly covered | [Kolibri](https://github.com/learningequality/kolibri) | MIT | Mac, Windows, Linux, Android |  | Kolibri brings free lessons to schools without internet. Practice that adapts to each child is missing. |
| **Duxbury Braille Translator** | Exists | [BrailleBlaster](https://github.com/aphtech/brailleblaster) | GPL-3.0 | Mac, Windows, Linux |  |  |

## Science, statistics and maps

| Paid tool | Status | Try first | Licence | Runs on | Others | Note |
| --- | --- | --- | --- | --- | --- | --- |
| **MATLAB and Simulink** | Missing: partly covered | [GNU Octave](https://github.com/gnu-octave/octave) | GPL-3.0 | Mac, Windows, Linux | [Scilab](https://gitlab.com/scilab/scilab) | Octave runs much MATLAB code. Simulink and the toolboxes are the gap. |
| **Mathematica** | Exists | [SageMath](https://github.com/sagemath/sage) | GPL-3.0 | Mac, Linux |  |  |
| **SPSS** | Exists | [JASP](https://github.com/jasp-stats/jasp-desktop) | AGPL-3.0 | Mac, Windows, Linux | [jamovi](https://github.com/jamovi/jamovi), [R](https://github.com/wch/r-source) |  |
| **SAS and Stata** | Exists | [R](https://github.com/wch/r-source) | GPL-2.0 | Mac, Windows, Linux |  |  |
| **GraphPad Prism and OriginPro** | New, unproven | [SigCurve](https://github.com/jameshyojaelee/SigCurve) (new) | MIT | Mac, Windows, Linux, Web browser | [Helix](https://github.com/mickaphd/Helix) (new), [jamovi](https://github.com/jamovi/jamovi), [LabPlot](https://github.com/KDE/labplot) | Two projects from this year aim at Prism. Check their numbers before you publish. |
| **ChemDraw** | Exists | [Ketcher](https://github.com/epam/ketcher) | Apache-2.0 | Web browser |  |  |
| **NVivo and MAXQDA** | Exists | [QualCoder](https://github.com/ccbogel/QualCoder) | LGPL-3.0 | Mac, Windows, Linux | [Taguette](https://github.com/remram44/taguette) (quiet) |  |
| **LabWare** | Exists | [SENAITE](https://github.com/senaite/senaite.core) | GPL-2.0 | Web browser |  |  |
| **Covidence** | Missing: partly covered | [ASReview](https://github.com/asreview/asreview) | Apache-2.0 | Mac, Windows, Linux, Web browser |  | Choosing which papers to read is covered. Two people taking data out and settling differences is not. |
| **Gurobi, CPLEX and GAMS** | Exists | [OR-Tools](https://github.com/google/or-tools) | Apache-2.0 | Mac, Windows, Linux | [HiGHS](https://github.com/ERGO-Code/HiGHS), [SCIP](https://github.com/scipopt/scip), [Pyomo](https://github.com/Pyomo/pyomo), [JuMP](https://github.com/jump-dev/JuMP.jl) |  |
| **Minitab and JMP** | Exists | [JASP](https://github.com/jasp-stats/jasp-desktop) | AGPL-3.0 | Mac, Windows, Linux | [jamovi](https://github.com/jamovi/jamovi), [R](https://github.com/wch/r-source), [Minijmp](https://github.com/garrydu/Minijmp) |  |
| **Crystal Ball and @RISK** | Missing: partly covered | [OpenRiskSim](https://github.com/fernandevdaza/openrisksim) (quiet, new) | GPL-3.0 | Mac, Windows, Linux, Web browser |  |  |
| **Gaussian and VASP** | Exists | [CP2K](https://github.com/cp2k/cp2k) | GPL-2.0 | Mac, Linux | [Psi4](https://github.com/psi4/psi4), [Quantum ESPRESSO](https://github.com/QEF/q-e), [NWChem](https://github.com/nwchemgit/nwchem), [Avogadro](https://github.com/OpenChemistry/avogadroapp), [GPAW](https://gitlab.com/gpaw/gpaw) |  |
| **Materials Studio** | Missing: partly covered | [LAMMPS](https://github.com/lammps/lammps) | GPL-2.0 | Mac, Windows, Linux | [GROMACS](https://github.com/gromacs/gromacs), [Avogadro](https://github.com/OpenChemistry/avogadroapp) | LAMMPS and GROMACS do the sums. One window that joins them is missing. |
| **MCNP** | Exists | [OpenMC](https://github.com/openmc-dev/openmc) | MIT | Mac, Linux | [Geant4](https://github.com/Geant4/geant4) (quiet) |  |
| **HighScore Plus and TOPAS** | Exists | [GSAS-II](https://github.com/AdvancedPhotonSource/GSAS-II) | GSAS-II Open Source License | Mac, Windows, Linux |  |  |
| **MestReNova** | Exists | [NMRium](https://github.com/cheminfo/nmrium) | MIT | Web browser |  |  |
| **Vernier Graphical Analysis and PASCO Capstone** | Missing: partly covered | [phyphox](https://github.com/phyphox/phyphox-android) | GPL-3.0 | iOS, Android | [LabPlot](https://github.com/KDE/labplot), [Tracker](https://github.com/OpenSourcePhysics/tracker) | phyphox measures with the sensors in a phone. Reading the makers' own sensors is missing. |
| **E-Prime and Gorilla** | Exists | [PsychoPy](https://github.com/psychopy/psychopy) | GPL-3.0 | Mac, Windows, Linux | [jsPsych](https://github.com/jspsych/jsPsych), [OpenSesame](https://github.com/open-cogsci/OpenSesame) |  |
| **Tobii Pro and EyeLink** | Exists, short of people | [Pupil](https://github.com/pupil-labs/pupil) (quiet) | LGPL-3.0 | Mac, Windows, Linux |  |  |
| **ScholarOne and Editorial Manager** | Exists | [OJS](https://github.com/pkp/ojs) | GPL-3.0 | Web browser |  |  |
| **Petrel and Kingdom** | Exists | [OpendTect](https://github.com/OpendTect/OpendTect) | GPL-3.0 | Mac, Windows, Linux |  |  |
| **Leapfrog and Surpac** | Missing: partly covered | [GemPy](https://github.com/gempy-project/gempy) | EUPL-1.2 | Mac, Windows, Linux | [LoopStructural](https://github.com/Loop3D/LoopStructural) | They build the model of the ground, for programmers. Planning the mine is missing. |
| **Visual MODFLOW and GMS** | Exists | [MODFLOW 6](https://github.com/MODFLOW-ORG/modflow6) | CC0-1.0\* | Mac, Windows, Linux | [FloPy](https://github.com/modflowpy/flopy)\* |  |
| **ENVI and ERDAS Imagine** | Exists | [Orfeo ToolBox](https://github.com/orfeotoolbox/OTB) | Apache-2.0 | Windows, Linux | [QGIS](https://github.com/qgis/QGIS) |  |
| **TerraScan and LAStools** | Exists | [CloudCompare](https://github.com/CloudCompare/CloudCompare) | GPL-2.0 | Mac, Windows, Linux | [PDAL](https://github.com/PDAL/PDAL) |  |

## Files, backup and virtual machines

| Paid tool | Status | Try first | Licence | Runs on | Others | Note |
| --- | --- | --- | --- | --- | --- | --- |
| **Dropbox, Box and OneDrive** | Exists | [Nextcloud](https://github.com/nextcloud/server) | AGPL-3.0 | Mac, Windows, Linux, iOS, Android, Web browser | [OpenCloud](https://github.com/opencloud-eu/opencloud), [Seafile](https://github.com/haiwen/seafile-server), [Syncthing](https://github.com/syncthing/syncthing) |  |
| **Backblaze and Carbonite** | Exists | [restic](https://github.com/restic/restic) | BSD-2-Clause | Mac, Windows, Linux | [Kopia](https://github.com/kopia/kopia), [Duplicati](https://github.com/duplicati/duplicati) (paid parts) | The backup software is open. You still need somewhere to store the copy. |
| **Acronis** | Exists | [UrBackup](https://github.com/uroni/urbackup_backend) | AGPL-3.0 | Mac, Windows, Linux |  |  |
| **Veeam** | Exists | [Bareos](https://github.com/bareos/bareos) | AGPL-3.0 | Mac, Windows, Linux | [Proxmox VE](https://github.com/proxmox/pve-manager) |  |
| **VMware vSphere** | Exists | [XCP-ng](https://github.com/xcp-ng/xcp) | GPL-2.0 | Its own device | [Proxmox VE](https://github.com/proxmox/pve-manager), [Incus](https://github.com/lxc/incus) |  |
| **Parallels Desktop** | New, unproven | [BoxCraft](https://github.com/storytold/boxcraft) (new) | Apache-2.0 | Mac, Windows, Linux | [UTM](https://github.com/utmapp/UTM) | Fast 3D graphics in Windows is the gap. |
| **Unraid** | Exists | [openmediavault](https://github.com/openmediavault/openmediavault) | GPL-3.0 | Web browser, Its own device | [TrueNAS](https://github.com/truenas/middleware) |  |
| **WinRAR** | Exists | [PeaZip](https://github.com/peazip/PeaZip) | LGPL-3.0 | Mac, Windows, Linux | [7-Zip](https://github.com/ip7z/7zip) (quiet) |  |

## Security and remote access

| Paid tool | Status | Try first | Licence | Runs on | Others | Note |
| --- | --- | --- | --- | --- | --- | --- |
| **1Password and LastPass** | Exists | [Vaultwarden](https://github.com/dani-garcia/vaultwarden) | AGPL-3.0 | Web browser | [KeePassXC](https://github.com/keepassxreboot/keepassxc), [Passbolt](https://github.com/passbolt/passbolt_api), [Bitwarden](https://github.com/bitwarden/clients) (paid parts) |  |
| **TeamViewer and AnyDesk** | Exists | [RustDesk](https://github.com/rustdesk/rustdesk) | AGPL-3.0 | Mac, Windows, Linux, iOS, Android | [MeshCentral](https://github.com/Ylianst/MeshCentral) |  |
| **Citrix** | Missing: partly covered | [KasmVNC](https://github.com/kasmtech/KasmVNC) | GPL-2.0 | Linux, Web browser | [Apache Guacamole](https://github.com/apache/guacamole-client) | Reaching one machine from a browser works. Publishing Windows apps to many people does not. |
| **Jamf and Intune** | Missing: paid parts only | [Fleet](https://github.com/fleetdm/fleet) (paid parts) | MIT | Mac, Windows, Linux, Web browser | [MicroMDM](https://github.com/micromdm/micromdm) (quiet) | Fleet manages Macs, Windows and phones. Several features need a paid licence. |
| **NinjaOne** | Missing: paid parts only | [Breeze](https://github.com/LanternOps/breeze) (paid parts, new) | AGPL-3.0 | Mac, Windows, Linux, Web browser | [Tactical RMM](https://github.com/amidaware/tacticalrmm) (not open source), [MeshCentral](https://github.com/Ylianst/MeshCentral) | Breeze is close, but parts of it need a paid licence. Tactical RMM isn't under an open source one. |
| **Tailscale** | Exists | [Headscale](https://github.com/juanfont/headscale) | BSD-3-Clause | Mac, Linux | [NetBird](https://github.com/netbirdio/netbird) |  |
| **Zscaler and Cloudflare Access** | Missing: partly covered | [NetBird](https://github.com/netbirdio/netbird) | AGPL-3.0 | Mac, Windows, Linux, iOS, Android, Web browser | [Pomerium](https://github.com/pomerium/pomerium), [OpenZiti](https://github.com/openziti/ziti) | Private access to your own apps is covered. Filtering all web traffic is not. |
| **Norton and Malwarebytes** | Missing: partly covered | [ClamAV](https://github.com/Cisco-Talos/clamav) | GPL-2.0 | Mac, Windows, Linux |  | Finding known viruses works. Keeping up with new ones takes a lab. |
| **CrowdStrike Falcon** | Missing: partly covered | [Wazuh](https://github.com/wazuh/wazuh) | GPL-2.0 and AGPL-3.0 | Mac, Windows, Linux | [Velociraptor](https://github.com/Velocidex/velociraptor) | Wazuh watches and reports. Stopping an attack on its own is behind. |
| **Nessus** | Exists | [OpenVAS](https://github.com/greenbone/openvas-scanner) | GPL-2.0 | Linux |  |  |
| **Burp Suite Professional** | Exists | [ZAP](https://github.com/zaproxy/zaproxy) | Apache-2.0 | Mac, Windows, Linux |  |  |
| **Little Snitch** | Exists | [OpenSnitch](https://github.com/evilsocket/opensnitch) | GPL-3.0 | Linux | [LuLu](https://github.com/objective-see/LuLu) |  |
| **IDA Pro** | Exists | [Ghidra](https://github.com/NationalSecurityAgency/ghidra) | Apache-2.0 | Mac, Windows, Linux |  |  |
| **Fortinet and Sophos firewalls** | Exists | [OPNsense](https://github.com/opnsense/core) | BSD-2-Clause | Its own device |  |  |
| **Teleport and StrongDM** | Exists | [Warpgate](https://github.com/warp-tech/warpgate) | Apache-2.0 | Mac, Linux, Web browser |  |  |
| **KnowBe4** | Exists, short of people |  |  |  | [Gophish](https://github.com/gophish/gophish) (stopped) | Sending the test emails works. Training courses are missing. |
| **NextDNS** | Exists | [Pi-hole](https://github.com/pi-hole/pi-hole) | EUPL-1.2 | Linux | [AdGuard Home](https://github.com/AdguardTeam/AdGuardHome) |  |
| **Parsec** | Exists | [Sunshine](https://github.com/SunshineStream/Sunshine) | GPL-3.0 | Mac, Windows, Linux |  |  |
| **Proofpoint and Mimecast** | Exists | [Proxmox Mail Gateway](https://github.com/proxmox/pmg-api) | AGPL-3.0 | Web browser, Its own device | [Rspamd](https://github.com/rspamd/rspamd) | Spam, viruses and quarantine are covered. Links aren't checked again when someone clicks. |
| **Idira (CyberArk)** | Exists | [JumpServer](https://github.com/jumpserver/jumpserver) | GPL-3.0 | Web browser |  |  |
| **Microsoft Purview and Symantec DLP** | New, unproven | [BSC DLP Community](https://github.com/marianabsctba/BSC_DLP_Community) (new) | AGPL-3.0 | Windows, Linux | [Manara](https://github.com/PritrakSecurity/manara) (new) | BSC DLP watches Windows and Linux computers, and is from this year. Manara keeps some features paid. |
| **Tines and Splunk SOAR** | Exists | [Shuffle](https://github.com/Shuffle/Shuffle) | AGPL-3.0 | Web browser |  |  |
| **EnCase and FTK** | Exists | [Autopsy](https://github.com/sleuthkit/autopsy) | Apache-2.0 | Windows, Linux |  |  |
| **Cellebrite** | Missing: partly covered | [Mobile Verification Toolkit](https://github.com/mvt-project/mvt) | MPL-2.0 | Mac, Linux | [ALEAPP](https://github.com/abrignoni/ALEAPP) | Reading a copy of a phone works. Making the copy from a locked phone doesn't. |
| **Qustodio and Bark** | Missing: partly covered | [ScreenGuard](https://github.com/adambie/screenguard) (new) | AGPL-3.0 | Linux, Android, Web browser | [Child Screen Time](https://github.com/childscreentime/cst) (stopped) | ScreenGuard is for Linux. Children mostly use phones, and the Android project has stopped. |
| **Truecaller and RoboKiller** | Missing: partly covered | [SpamBlocker](https://github.com/aj3423/SpamBlocker) | MIT | Android | [CallGuard](https://github.com/al-shukran/callguard) (new), [SpamSniper](https://github.com/ffimnsr/spam-sniper) (new) | SpamBlocker is for Android and SpamSniper for the iPhone. Naming an unknown caller works only in India, with CallGuard. |
| **Incogni and DeleteMe** | New, unproven | [auto-identity-remove](https://github.com/stephenlthorn/auto-identity-remove) (new) | MIT | Mac, Windows, Linux | [OpenOptOut](https://github.com/rlnunez/OpenOptOut) (new) | It asks data brokers in the United States to remove you. It is less than a year old. |
| **MailStore** | Exists | [Open Archiver](https://github.com/LogicLabs-OU/OpenArchiver) | AGPL-3.0 | Web browser | [Mail-Archiver](https://github.com/s1t5/mail-archiver) |  |
| **Maltego** | Exists | [Flowsint](https://github.com/flowsint/flowsint) | Apache-2.0 | Web browser |  |  |

## Desktop utilities

| Paid tool | Status | Try first | Licence | Runs on | Others | Note |
| --- | --- | --- | --- | --- | --- | --- |
| **Raycast Pro and Alfred** | Exists | [Flow Launcher](https://github.com/Flow-Launcher/Flow.Launcher) | MIT | Windows | [Vicinae](https://github.com/vicinaehq/vicinae), [Ueli](https://github.com/oliverschwendener/ueli) (stopped) | Good on Windows and Linux. The Mac is behind. |
| **Magnet** | Exists | [Rectangle](https://github.com/rxhanson/Rectangle) | MIT | Mac |  |  |
| **TextExpander** | Exists | [Espanso](https://github.com/espanso/espanso) | GPL-3.0 | Mac, Windows, Linux |  |  |
| **Paste** | Exists | [Maccy](https://github.com/p0deje/Maccy) | MIT | Mac | [CopyQ](https://github.com/hluk/CopyQ) |  |
| **Bartender** | New, unproven | [Thaw](https://github.com/thaw-app/Thaw) (new) | GPL-3.0 | Mac | [Ice](https://github.com/jordanbaird/Ice) (stopped) |  |
| **iStat Menus** | Exists | [Stats](https://github.com/exelban/stats) | MIT | Mac |  |  |
| **CleanMyMac** | New, unproven | [PureMac](https://github.com/momenbasel/PureMac) (new) | MIT | Mac | [Kudu](https://github.com/AdventDevInc/kudu) (new), [MacSai](https://github.com/iliyami/MacSai) (new), [Burrow](https://github.com/caezium/burrow) (new), [Mole](https://github.com/tw93/Mole), [BleachBit](https://github.com/bleachbit/bleachbit) |  |
| **Internet Download Manager** | Exists | [AB Download Manager](https://github.com/amir1376/ab-download-manager) | Apache-2.0 | Mac, Windows, Linux, Android | [Mister Download Manager](https://github.com/anefzaoui/misterdownloadmanager) (new) |  |
| **Keyboard Maestro and BetterTouchTool** | Exists, falls short | [AutoHotkey](https://github.com/AutoHotkey/AutoHotkey) | GPL-2.0 | Windows | [Hammerspoon](https://github.com/Hammerspoon/hammerspoon) (quiet) | Both need you to write a script. Building a macro by clicking is missing. ([source](https://www.hammerspoon.org/)) |
| **Wallpaper Engine** | Exists | [Lively Wallpaper](https://github.com/lively-community/lively) | GPL-3.0 | Windows |  |  |
| **Start11** | Exists | [Open-Shell](https://github.com/Open-Shell/Open-Shell-Menu) | MIT | Windows |  |  |
| **Freedom and Cold Turkey** | Exists | [SelfControl](https://github.com/SelfControlApp/selfcontrol) | GPL-3.0 | Mac |  |  |
| **RescueTime** | Exists | [ActivityWatch](https://github.com/ActivityWatch/activitywatch) | MPL-2.0 | Mac, Windows, Linux, Android |  |  |
| **Paragon NTFS** | New, unproven | [NTFSTool](https://github.com/ntfstool/ntfstool) (paid parts) | MIT | Mac | [ntfs-macos](https://github.com/kurok/ntfs-macos) (new) | NTFSTool is free, but the part that writes to the disk comes without its source code. ntfs-macos is open but still a preview, and its page says not to use it on drives that matter. |
| **Revo Uninstaller** | Exists | [Bulk Crap Uninstaller](https://github.com/BCUninstaller/Bulk-Crap-Uninstaller) | Apache-2.0 | Windows |  | It works well, and its page says it is looking for maintainers. ([source](https://github.com/BCUninstaller/Bulk-Crap-Uninstaller)) |
| **Synergy** | Exists | [Deskflow](https://github.com/deskflow/deskflow) | GPL-2.0 | Mac, Windows, Linux |  |  |
| **Total Commander and Directory Opus** | Exists | [Double Commander](https://github.com/doublecmd/doublecmd) | GPL-2.0 | Mac, Windows, Linux | [muCommander](https://github.com/mucommander/mucommander) |  |
| **Disk Drill and EaseUS Data Recovery** | New, unproven | [RecovMe](https://github.com/trevnedai/recovme) (new) | GPL-3.0 | Mac, Windows | [Open Recovr](https://github.com/jlerouge/open-recovr) (new), [TestDisk and PhotoRec](https://github.com/cgsecurity/testdisk) | Both show what they found and let you save it. They are months old. |
| **CamScanner and Adobe Scan** | Exists | [OSS Document Scanner](https://github.com/ossappscollective/OSS-DocumentScanner) | MIT | iOS, Android |  |  |
| **ABBYY FineReader** | Exists | [gImageReader](https://github.com/manisandro/gImageReader) | GPL-3.0 | Windows, Linux | [OCRmyPDF](https://github.com/ocrmypdf/OCRmyPDF), [NAPS2](https://github.com/cyanfish/naps2), [Umi-OCR](https://github.com/hiroi-sora/Umi-OCR) (stopped) |  |
| **JAWS** | Exists | [NVDA](https://github.com/nvaccess/nvda) | GPL-2.0 | Windows |  |  |
| **Speechify** | Exists | [OpenReader](https://github.com/richardr1126/openreader) | MIT | Mac, Windows, Linux, iOS, Web browser | [Readest](https://github.com/readest/readest) |  |
| **Tobii Dynavox** | Exists | [OptiKey](https://github.com/OptiKey/OptiKey) | GPL-3.0 | Windows |  |  |

## Apps that come with your hardware

| Paid tool | Status | Try first | Licence | Runs on | Others | Note |
| --- | --- | --- | --- | --- | --- | --- |
| **Logitech Options+** | New, unproven | [OpenLogi](https://github.com/AprilNEA/OpenLogi) (new) | Apache-2.0 | Mac, Windows, Linux | [Mouser](https://github.com/TomBadash/Mouser) (new), [Solaar](https://github.com/pwr-Solaar/Solaar), [LinearMouse](https://github.com/linearmouse/linearmouse), [Piper](https://github.com/libratbag/piper) (quiet) | OpenLogi and Mouser are both less than a year old, and OpenLogi says it may still change a lot. Solaar is older and for Linux. |
| **Razer Synapse and Corsair iCUE** | New, unproven | [Secretarybird](https://github.com/infinityInfinite/secbird) (new) | Apache-2.0 | Windows, Linux | [UnSynapsed](https://github.com/remesis/UnSynapsed) (new), [OpenRGB](https://github.com/CalcProgrammer1/OpenRGB), [OpenRazer](https://github.com/openrazer/openrazer), [ckb-next](https://github.com/ckb-next/ckb-next), [NagaController](https://github.com/DParent10/NagaController), [Piper](https://github.com/libratbag/piper) (quiet) | Two new projects set buttons, macros and lights on Razer devices. For Corsair, buttons and macros work on Linux only. |
| **Elgato Stream Deck app** | Exists | [OpenDeck](https://github.com/nekename/OpenDeck) | GPL-3.0 | Mac, Windows, Linux | [Bitfocus Companion](https://github.com/bitfocus/companion) |  |
| **HP Smart and other printer apps** | New, unproven | [Inkvolt](https://github.com/gabandres/inkvolt) (new) | AGPL-3.0 | Mac, Windows | [NAPS2](https://github.com/cyanfish/naps2), [PAPPL](https://github.com/michaelrsweet/pappl) | Inkvolt shows ink, scans and copies with any brand, on Windows. It is months old. |
| **VueScan and SilverFast** | Missing: partly covered | [NAPS2](https://github.com/cyanfish/naps2) | GPL-2.0 | Mac, Windows, Linux | [MacScannerX](https://github.com/HassanNiazi/MacScannerX) (new) | Paper is covered. Film, slides and most scanners without a driver are not. |
| **iMazing** | New, unproven | [Phosphor](https://github.com/momenbasel/Phosphor) (new) | MIT | Mac | [libimobiledevice](https://github.com/libimobiledevice/libimobiledevice), [iBackep](https://github.com/redromnon/iBackep) (quiet) | Phosphor is for the Mac and is less than a year old. |
| **Duet Display and Luna Display** | New, unproven | [OpenDisplay](https://github.com/peetzweg/opendisplay) (new) | GPL-3.0 | Mac, Windows, Linux, iOS, Android |  |  |
| **AirServer and Reflector** | Exists | [UxPlay](https://github.com/FDH2/UxPlay) | GPL-3.0 | Mac, Windows, Linux |  |  |
| **BetterDisplay** | Exists | [MonitorControl](https://github.com/MonitorControl/MonitorControl) | MIT | Mac | [Crisp](https://github.com/didriksg/Crisp) (new) |  |
| **Fitbit, Whoop and Garmin apps** | Missing: partly covered | [Gadgetbridge](https://codeberg.org/Freeyourgadget/Gadgetbridge) | AGPL-3.0 | Android |  | Gadgetbridge needs no account and supports many watches. It is for Android only. |
| **OBDeleven and VCDS** | New, unproven | [Caruspex](https://github.com/SenseiIssei/Caruspex) (new) | MIT | Mac, Windows, Linux, Android, Web browser | [OpenVehicleDiag](https://github.com/rnd-ash/OpenVehicleDiag) (stopped) | Caruspex says it covers every brand. It is a few months old. |
| **AirDrop and Quick Share** | Exists | [LocalSend](https://github.com/localsend/localsend) | Apache-2.0 | Mac, Windows, Linux, iOS, Android | [KDE Connect](https://github.com/KDE/kdeconnect-kde) |  |
| **Withings and Renpho scales** | Exists | [openScale](https://github.com/oliexdev/openScale) | GPL-3.0 | Android |  |  |
| **Niimbot and other label printer apps** | Exists | [NiimBlue](https://github.com/MultiMote/niimblue) | MIT | Windows, Android, Web browser |  |  |

## Personal life and hobbies

| Paid tool | Status | Try first | Licence | Runs on | Others | Note |
| --- | --- | --- | --- | --- | --- | --- |
| **Google Photos and iCloud Photos** | Exists | [Immich](https://github.com/immich-app/immich) | AGPL-3.0 | iOS, Android, Web browser | [PhotoPrism](https://github.com/photoprism/photoprism), [Ente](https://github.com/ente/ente) |  |
| **YNAB** | Exists | [Actual Budget](https://github.com/actualbudget/actual) | MIT | Mac, Windows, Linux, Web browser | [Firefly III](https://github.com/firefly-iii/firefly-iii) |  |
| **Monarch Money** | Exists | [Sure](https://github.com/we-promise/sure) | AGPL-3.0 | Mac, Android, Web browser | [Firefly III](https://github.com/firefly-iii/firefly-iii), [Ghostfolio](https://github.com/ghostfolio/ghostfolio) |  |
| **Splitwise Pro** | Exists | [Spliit](https://github.com/spliit-app/spliit) | MIT | Web browser |  |  |
| **TurboTax** | Missing: partly covered | [Direct File](https://github.com/IRS-Public/direct-file) (quiet) | CC0-1.0\* | Web browser |  | Every country is its own product, updated every year. |
| **Strava** | Missing: partly covered | [Endurain](https://github.com/endurain-project/endurain) | AGPL-3.0 | Web browser | [FitTrackee](https://github.com/SamR1/FitTrackee), [OpenAthlete](https://github.com/openathleteorg/openathlete), [Tempo](https://github.com/trevordavies095/tempo) | Endurain and FitTrackee keep and share your activities. You record them with another app. |
| **MyFitnessPal Premium** | Exists | [OpenNutriTracker](https://github.com/simonoppowa/OpenNutriTracker) | GPL-3.0 | iOS, Android | [wger](https://github.com/wger-project/wger) |  |
| **Family Tree Maker** | Exists | [Gramps](https://github.com/gramps-project/gramps) | GPL-2.0 | Mac, Windows, Linux |  |  |
| **Readwise Reader** | Missing: partly covered | [Karakeep](https://github.com/karakeep-app/karakeep) | AGPL-3.0 | iOS, Android, Web browser | [Linkwarden](https://github.com/linkwarden/linkwarden), [wallabag](https://github.com/wallabag/wallabag), [Readeck](https://codeberg.org/readeck/readeck) | Highlights, spaced review and one inbox for everything you read. |
| **Instapaper Premium** | Exists | [Karakeep](https://github.com/karakeep-app/karakeep) | AGPL-3.0 | iOS, Android, Web browser | [wallabag](https://github.com/wallabag/wallabag) |  |
| **Feedly Pro** | Exists | [FreshRSS](https://github.com/FreshRSS/FreshRSS) | AGPL-3.0 | Web browser | [Miniflux](https://github.com/miniflux/v2) |  |
| **Paprika** | Exists | [Mealie](https://github.com/mealie-recipes/mealie) | AGPL-3.0 | Web browser | [Tandoor Recipes](https://github.com/TandoorRecipes/recipes) (not open source) |  |
| **TripIt Pro** | New, unproven | [TREK](https://github.com/liketrek/TREK) (new) | AGPL-3.0 | iOS, Android, Web browser | [AdventureLog](https://github.com/seanmorley15/AdventureLog), [TRIP](https://github.com/itskovacs/trip) |  |
| **Rocket Money** | Exists | [Wallos](https://github.com/ellite/Wallos) | GPL-3.0 | Android, Web browser | [Sure](https://github.com/we-promise/sure) |  |
| **Calm and Headspace** | Exists | [Medito](https://github.com/meditohq/medito-app) | AGPL-3.0 | iOS, Android |  |  |
| **TrainingPeaks** | Exists | [GoldenCheetah](https://github.com/GoldenCheetah/GoldenCheetah) | GPL-3.0 | Mac, Windows, Linux | [OpenAthlete](https://github.com/openathleteorg/openathlete) |  |
| **Strong and Hevy** | Exists | [LiftLog](https://github.com/LiamMorrow/LiftLog) | AGPL-3.0 | iOS, Android | [wger](https://github.com/wger-project/wger) |  |
| **AllTrails and Gaia GPS** | Exists | [Organic Maps](https://github.com/organicmaps/organicmaps) | Apache-2.0 | iOS, Android | [OsmAnd](https://github.com/osmandapp/OsmAnd) (paid parts) |  |
| **Flo Premium** | Exists | [drip](https://gitlab.com/bloodyhealth/drip) | GPL-3.0 | iOS, Android |  |  |
| **Life360** | New, unproven | [Paralino](https://github.com/paralino/paralino) (new) | AGPL-3.0 | iOS, Android | [Dawarich](https://github.com/Freika/dawarich) |  |
| **ForeFlight** | Missing: partly covered | [Enroute](https://github.com/Akaflieg-Freiburg/enroute) | GPL-3.0 | Mac, Linux, iOS, Android | [OpenEFB](https://github.com/sternryan/openefb) (new), [AvareX](https://github.com/apps4av/avarex) (not open source), [Blueside](https://github.com/l984-451/blueside) (not open source, quiet, new) | Enroute is open and flies in good weather. Flying by instruments needs AvareX or Blueside, and neither is under an open licence. |
| **Navionics** | Exists | [OpenCPN](https://github.com/OpenCPN/OpenCPN) | GPL-2.0 | Mac, Windows, Linux, Android |  | The plotter is open. Charts come from each country, and some are sold. |
| **Zwift and TrainerRoad** | New, unproven | [REZVIVO](https://github.com/thpg/rezvivo) (new) | GPL-3.0 | Windows, Android | [VeloForge](https://github.com/hmaltawil/veloforge-1) (new), [WattRoom](https://github.com/natrontech/wattroom) (new), [Penguin Pass](https://github.com/shotah/penguin_pass) (new), [GoldenCheetah](https://github.com/GoldenCheetah/GoldenCheetah), [Auuki](https://github.com/dvmarinoff/Auuki) | Four projects from this year ride in 3D. WattRoom lets friends ride together. |
| **Hudl and Dartfish** | Missing: partly covered | [Kinovea](https://github.com/Kinovea/Kinovea) | GPL-2.0 | Windows | [Tracker](https://github.com/OpenSourcePhysics/tracker), [Basketball Video Analyzer](https://github.com/kauredo/basketball-video-analyzer) | Tagging a whole match works for basketball. Other sports, and watching together online, are missing. |
| **Ham Radio Deluxe** | Exists | [CQRLOG](https://github.com/ok2cqr/cqrlog) | GPL-2.0 | Mac, Windows, Linux |  |  |
| **PictureThis and Planta** | New, unproven | [OpenPlants](https://github.com/domai-tb/OpenPlants) (new) | AGPL-3.0 | Android |  | OpenPlants names plants on the phone itself. It is a few months old. |
| **Audible** | Missing: partly covered | [Audiobookshelf](https://github.com/audiobookshelf/audiobookshelf) | GPL-3.0 | iOS, Android, Web browser |  | It plays the audiobooks you have. Buying new ones is missing. |
| **Goodreads and StoryGraph** | Exists | [Open Library](https://github.com/internetarchive/openlibrary) | AGPL-3.0 | Web browser | [BookWyrm](https://codeberg.org/bookwyrm-social/bookwyrm) |  |
| **TeslaFi and Tessie** | Exists | [TeslaMate](https://github.com/teslamate-org/teslamate) | AGPL-3.0 | Web browser |  |  |
| **LogTen** | Exists | [OpenPilotLog](https://github.com/fiffty-50/openPilotLog) | GPL-3.0 | Mac, Windows, Linux |  |  |
| **BeerSmith and Brewfather** | Exists | [Brewtarget](https://github.com/Brewtarget/brewtarget) | GPL-3.0 | Mac, Windows, Linux |  |  |
| **TrainController and iTrain** | Exists | [JMRI](https://github.com/JMRI/JMRI) | GPL-2.0 | Mac, Windows, Linux |  |  |

## Games

| Paid tool | Status | Try first | Licence | Runs on | Others | Note |
| --- | --- | --- | --- | --- | --- | --- |
| **Roll20 and D&D Beyond** | Exists | [MapTool](https://github.com/RPTools/maptool) | AGPL-3.0 | Mac, Windows, Linux | [PlanarAlly](https://github.com/Kruptein/PlanarAlly), [Atlas VTT](https://github.com/atlas-vtt/atlas-vtt) (new) | The table is covered. The official rule books are sold separately. |
| **Inkarnate and Dungeondraft** | Missing: partly covered | [Fantasy Map Generator](https://github.com/Azgaar/Fantasy-Map-Generator) | MIT | Mac, Windows, Linux, Web browser |  | It makes whole worlds by itself. Drawing your own town or dungeon with good artwork is missing. |
| **ChessBase** | Exists | [En Croissant](https://github.com/franciscoBSalgueiro/en-croissant) | GPL-3.0 | Mac, Windows, Linux |  |  |
| **Minecraft** | Exists | [Luanti](https://github.com/luanti-org/luanti) | LGPL-2.1 | Mac, Windows, Linux, Android | [VoxeLibre](https://github.com/VoxeLibre/VoxeLibre) | VoxeLibre is the closest to Minecraft. It runs on Luanti, which has many other games too. |
| **Roblox** | Missing: partly covered | [Luanti](https://github.com/luanti-org/luanti) | LGPL-2.1 | Mac, Windows, Linux, Android |  | Anyone can make and share worlds in Luanti. Simple building tools, free hosting and a way to pay creators are missing. |
| **The Sims** | Missing: partly covered | [FreeSO](https://github.com/riperiperi/FreeSO) | MPL-2.0 | Mac, Windows, Linux |  | FreeSO rebuilds The Sims Online and needs that game's files. |
| **Stardew Valley and Animal Crossing** | Missing |  |  |  |  | We found only demos and unfinished copies. |
| **Terraria** | Missing: partly covered | [Sandbox-2D](https://github.com/Acerx-AMJ/Sandbox-2D) | MIT | Windows, Linux |  | It is small and early. |
| **Factorio and Satisfactory** | Missing: partly covered | [Mindustry](https://github.com/Anuken/Mindustry) | GPL-3.0 | Mac, Windows, Linux, iOS, Android | [shapez](https://github.com/tobspr-games/shapez.io) (quiet) | Mindustry mixes factories with enemy waves, and shapez has only shapes. A big factory in 3D is missing. |
| **Civilization** | Exists | [Unciv](https://github.com/yairm210/Unciv) | MPL-2.0 | Mac, Windows, Linux, Android | [Freeciv](https://github.com/freeciv/freeciv) |  |
| **Age of Empires** | Exists | [0 A.D.](https://gitea.wildfiregames.com/0ad/0ad) | GPL-2.0 | Mac, Windows, Linux | [openage](https://github.com/SFTtech/openage) |  |
| **StarCraft II and Command & Conquer** | Exists | [Beyond All Reason](https://github.com/beyond-all-reason/Beyond-All-Reason) | GPL-2.0 | Windows, Linux | [Warzone 2100](https://github.com/Warzone2100/warzone2100), [OpenHV](https://github.com/OpenHV/OpenHV), [Zero-K](https://github.com/ZeroK-RTS/Zero-K), [OpenRA](https://github.com/OpenRA/OpenRA) | OpenRA plays the old Command & Conquer games with their own files. |
| **Warcraft III** | Missing: partly covered | [Warsmash](https://github.com/Retera/WarsmashModEngine) | AGPL-3.0 | Mac, Windows, Linux |  | Warsmash needs the files of a bought copy. |
| **Heroes of Might and Magic** | Missing: partly covered | [VCMI](https://github.com/vcmi/vcmi) | GPL-2.0 | Mac, Windows, Linux, iOS, Android | [fheroes2](https://github.com/ihhub/fheroes2) | Both need the original game's files. |
| **Fire Emblem and Advance Wars** | Exists | [Battle for Wesnoth](https://github.com/wesnoth/wesnoth) | GPL-2.0 | Mac, Windows, Linux, iOS, Android |  |  |
| **Planet Coaster and RollerCoaster Tycoon** | New, unproven | [FreeRCT](https://github.com/FreeRCT/FreeRCT) | GPL-2.0 | Mac, Windows, Linux | [OpenRCT2](https://github.com/OpenRCT2/OpenRCT2) | OpenRCT2 needs the original game's files. FreeRCT has its own and is unfinished. |
| **Planet Zoo and Zoo Tycoon** | Missing: partly covered | [OpenZT2](https://github.com/overyonder/openzt2) (new) | MIT | Mac, Windows, Linux |  | OpenZT2 rebuilds an old game's engine and needs its files. |
| **Transport Fever** | Exists | [OpenTTD](https://github.com/OpenTTD/OpenTTD) | GPL-2.0 | Mac, Windows, Linux | [Simutrans](https://github.com/simutrans/simutrans) |  |
| **Cities: Skylines** | Missing: partly covered | [LinCity-NG](https://github.com/lincity-ng/lincity-ng) | GPL-2.0 | Windows, Linux | [Cytopia](https://github.com/CytopiaTeam/Cytopia) (quiet) | Both are small and in an older style. A city with modern roads and traffic is missing. |
| **Diablo** | Exists | [Flare](https://github.com/flareteam/flare-game) | CC-BY-SA-3.0\* | Mac, Windows, Linux, Android | [DevilutionX](https://github.com/diasurgical/DevilutionX) (not open source) | DevilutionX plays the first Diablo with its own files. Its licence isn't open source. |
| **The Elder Scrolls** | Missing: partly covered | [OpenMW](https://github.com/OpenMW/openmw) | GPL-3.0 | Mac, Windows, Linux | [Daggerfall Unity](https://github.com/Interkarma/daggerfall-unity) | Both play older games in the series with their files. An open world of that size is missing. |
| **Doom and Quake** | Exists | [Freedoom](https://github.com/freedoom/freedoom) | BSD | Mac, Windows, Linux | [Xonotic](https://github.com/xonotic/xonotic), [UZDoom](https://github.com/UZDoom/UZDoom) |  |
| **Call of Duty and Battlefield** | Missing: partly covered | [Hypersomnia](https://github.com/TeamHypersomnia/Hypersomnia) | AGPL-3.0 | Mac, Windows, Linux, Web browser | [Unvanquished](https://github.com/Unvanquished/Unvanquished), [Red Eclipse](https://github.com/redeclipse/base) | These are fast arena games. A modern military one with big maps is missing. |
| **Fortnite and PUBG** | Missing: partly covered | [Suroi](https://github.com/HasangerGames/suroi) | GPL-3.0 | Web browser |  | Suroi is a battle royale seen from above, in the browser. |
| **Mario Kart** | Exists | [SuperTuxKart](https://github.com/supertuxkart/stk-code) | GPL-3.0 | Mac, Windows, Linux, Android |  |  |
| **Super Mario** | Exists | [SuperTux](https://github.com/SuperTux/supertux) | GPL-3.0 | Mac, Windows, Linux, Android |  |  |
| **Pokémon** | New, unproven | [Tuxemon](https://github.com/Tuxemon/Tuxemon) | GPL-3.0 | Mac, Windows, Linux | [Pokémon Showdown](https://github.com/smogon/pokemon-showdown) | Tuxemon has its own monsters and an unfinished story. Showdown has only the battles. |
| **Worms** | Exists | [Hedgewars](https://github.com/hedgewars/hw) | GPL-2.0 | Mac, Windows, Linux |  |  |
| **Guitar Hero and Rock Band** | Exists | [YARG](https://github.com/YARC-Official/YARG) | LGPL-3.0 | Mac, Windows, Linux |  |  |
| **Beat Saber** | Missing: partly covered |  |  |  | [Moon Rider](https://github.com/supermedium/moonrider) (stopped) | Moon Rider runs in the headset's browser. It has stopped. |
| **Dance Dance Revolution** | Exists | [ITGmania](https://github.com/itgmania/itgmania) | GPL-3.0 | Mac, Windows, Linux | [Etterna](https://github.com/etternagame/etterna) |  |
| **Smule, KaraFun and SingStar** | Exists | [UltraStar Deluxe](https://github.com/UltraStar-Deluxe/USDX) | GPL-2.0 | Mac, Windows, Linux | [Performous](https://github.com/performous/performous) | You bring the songs. |
| **Magic: The Gathering Arena** | Exists | [Forge](https://github.com/Card-Forge/forge) | GPL-3.0 | Mac, Windows, Linux, Android | [XMage](https://github.com/magefree/mage), [Cockatrice](https://github.com/Cockatrice/Cockatrice) | The rules and thousands of cards work. The card names and pictures belong to Wizards of the Coast. |
| **Tabletop Simulator** | New, unproven | [Tabletop Club](https://github.com/drwhut/tabletop-club) | MIT | Mac, Windows, Linux | [VASSAL](https://github.com/vassalengine/vassal) |  |
| **Chess.com** | Exists | [Lichess](https://github.com/lichess-org/lila) | AGPL-3.0 | iOS, Android, Web browser |  |  |
| **GTO Wizard and PioSOLVER** | Exists, short of people | [TexasSolver](https://github.com/bupticybee/TexasSolver) (quiet) | AGPL-3.0 | Mac, Windows, Linux |  |  |
| **Football Manager** | New, unproven | [OpenFootManager](https://github.com/openfootmanager/openfootmanager) | GPL-3.0 | Mac, Windows, Linux |  |  |
| **EA Sports FC and NBA 2K** | Missing: partly covered |  |  |  | [Google Research Football](https://github.com/google-research/football) (stopped) | Google's football game was made for research and has stopped. |
| **Rocket League** | Missing: partly covered | [Nitroxide](https://github.com/EBonura/nitroxide) (new) | GPL-2.0 | Web browser, Its own device |  | Nitroxide is a small version for the first PlayStation. |
| **Pinball FX** | Exists | [Visual Pinball](https://github.com/vpinball/vpinball) | GPL-3.0 | Mac, Windows, Linux, iOS, Android, VR headsets, Web browser |  |  |
| **World of Warcraft** | New, unproven | [Veloren](https://github.com/veloren/veloren) | GPL-3.0 | Mac, Windows, Linux | [AzerothCore](https://github.com/azerothcore/azerothcore-wotlk), [Ryzom Core](https://github.com/ryzom/ryzomcore) | Veloren has its own world and is still early. AzerothCore is a server for Warcraft's own game. |
| **Elite Dangerous and EVE Online** | Missing: partly covered | [Endless Sky](https://github.com/endless-sky/endless-sky) | GPL-3.0 | Mac, Windows, Linux | [Pioneer](https://github.com/pioneerspacesim/pioneer), [Naev](https://github.com/naev/naev), [Oolite](https://github.com/OoliteProject/oolite) | Each is for one player. A galaxy that players share is missing. |
| **Victoria and Hearts of Iron** | Missing: partly covered | [TripleA](https://github.com/triplea-game/triplea) | GPL-3.0 | Mac, Windows, Linux | [Project Alice](https://github.com/schombert/Project-Alice), [OpenVic](https://github.com/OpenVicProject/OpenVic) | Project Alice and OpenVic need Victoria 2's files. TripleA is a board game about the same war. |
| **Anno and The Settlers** | Exists | [Widelands](https://github.com/widelands/widelands) | GPL-2.0 | Mac, Windows, Linux | [Return to the Roots](https://github.com/Return-To-The-Roots/s25client) |  |
| **Two Point Hospital** | Missing: partly covered | [CorsixTH](https://github.com/CorsixTH/CorsixTH) | Apache-2.0 | Mac, Windows, Linux |  | CorsixTH needs the files of Theme Hospital. |
| **Spore** | New, unproven | [Thrive](https://github.com/Revolutionary-Games/Thrive) | GPL-3.0 | Mac, Windows, Linux |  |  |
| **Street Fighter and Tekken** | Missing: partly covered | [Ikemen GO](https://github.com/ikemen-engine/Ikemen-GO) | MIT | Mac, Windows, Linux, iOS, Android | [OpenBOR](https://github.com/DCurrent/openbor) | Both are engines. A finished game with its own fighters is missing. |
| **Among Us** | Missing: partly covered | [Impostor](https://github.com/Impostor/Impostor) | GPL-3.0 | Mac, Windows, Linux |  | Impostor is only a server for the paid game. |
| **Jackbox Party Pack** | New, unproven | [OpenPartyGames](https://github.com/asaf-shitrit/openpartygames) (new) | AGPL-3.0 | Web browser | [Lantern Party](https://github.com/qthequartermasterman/lantern-party) (new) | Both are new and have only a few games. |
| **RimWorld** | Missing: partly covered | [Ingnomia](https://github.com/rschurade/Ingnomia) | AGPL-3.0 | Windows, Linux |  | Ingnomia is a colony game in an older style. |
| **Project Zomboid** | Exists | [Cataclysm: DDA](https://github.com/CleverRaven/Cataclysm-DDA) | Apache-2.0 | Mac, Windows, Linux, Android |  | Cataclysm is played in turns, and its pictures are simple. |
| **Slay the Spire** | Missing: partly covered | [Slay the Web](https://github.com/oskarrough/slaytheweb) (quiet) | AGPL-3.0 | Web browser | [End of Eden](https://github.com/BigJk/end_of_eden) (stopped) | Both are small and still need more cards and monsters. |
| **GeoGuessr** | Missing: partly covered | [GeoGuess](https://github.com/GeoGuess/GeoGuess) | MIT | Web browser | [WorldGuessr](https://github.com/codergautam/worldguessr) (not open source) | Both show Google's street pictures, which aren't open. Panoramax could take their place. |
| **Steam, Epic Games and GOG apps** | Missing: partly covered | [Playnite](https://github.com/JosefNemec/Playnite) | MIT | Windows | [Heroic](https://github.com/Heroic-Games-Launcher/HeroicGamesLauncher), [Lutris](https://github.com/lutris/lutris) | They start and update games you bought elsewhere. An open shop that pays game makers is missing. |
| **Xbox and PlayStation** | Missing: partly covered | [Bazzite](https://github.com/ublue-os/bazzite) | Apache-2.0 | Its own device | [ChimeraOS](https://github.com/ChimeraOS/chimeraos) | They turn a computer into a games console. Games made only for the paid ones don't run. |
| **Analogue, Evercade and other retro consoles** | Exists | [RetroArch](https://github.com/libretro/RetroArch) | GPL-3.0 | Mac, Windows, Linux, iOS, Android | [Batocera](https://github.com/batocera-linux/batocera.linux), [ROCKNIX](https://github.com/ROCKNIX/distribution), [RomM](https://github.com/rommapp/romm) | You bring your own games. |
| **GeForce NOW and Xbox Cloud Gaming** | Missing: partly covered | [Sunshine](https://github.com/SunshineStream/Sunshine) | GPL-3.0 | Mac, Windows, Linux | [Moonlight](https://github.com/moonlight-stream/moonlight-qt), [Wolf](https://github.com/games-on-whales/wolf) | They send games from your own computer to other screens. Renting a fast one by the month is missing. |
| **Nitrado and other game server hosts** | Exists | [Pterodactyl](https://github.com/pterodactyl/panel) | MIT | Web browser | [Pelican](https://github.com/pelican/panel) |  |
| **Second Life** | Exists | [OpenSimulator](https://github.com/opensim/opensim) | BSD | Mac, Windows, Linux | [Firestorm](https://github.com/FirestormViewer/phoenix-firestorm) |  |
| **RPG Maker** | New, unproven | [RPG Reactor](https://github.com/Psychronic-Games/RPGReactor) | MIT | Mac, Windows, Linux, Web browser | [GB Studio](https://github.com/chrismaltby/gb-studio), [EasyRPG Player](https://github.com/EasyRPG/Player) | RPG Reactor opens RPG Maker projects and is unfinished. GB Studio needs no code and makes games like those of the first Game Boy. |
| **World Anvil** | Missing: partly covered |  |  |  | [Kanka](https://github.com/owlchester/kanka) (not open source) | Kanka's licence forbids selling it, so it isn't open source. |

## Simulators and physics

| Paid tool | Status | Try first | Licence | Runs on | Others | Note |
| --- | --- | --- | --- | --- | --- | --- |
| **Microsoft Flight Simulator and X-Plane** | Exists | [FlightGear](https://gitlab.com/flightgear/flightgear) | GPL-2.0 | Mac, Windows, Linux | [JSBSim](https://github.com/JSBSim-Team/jsbsim) | FlightGear flies well. Its scenery is far simpler. |
| **Air Manager and SPAD.neXt** | Exists | [MobiFlight](https://github.com/MobiFlight/MobiFlight-Connector) | MIT | Windows, Its own device |  |  |
| **Liftoff and VelociDrone** | New, unproven | [ShramkoGSFPV](https://github.com/AndriiShramko/ShramkoGSFPV) (new) | MIT | Windows, Web browser |  | It flies through scans of real places, in the browser. |
| **Train Sim World and Train Simulator** | Exists | [OpenBVE](https://github.com/leezer3/OpenBVE) | Public domain and BSD-2-Clause | Mac, Windows, Linux | [Open Rails](https://github.com/openrails/openrails) |  |
| **BeamNG.drive** | Exists | [Rigs of Rods](https://github.com/RigsOfRods/rigs-of-rods) | GPL-3.0 | Windows, Linux |  |  |
| **iRacing and Assetto Corsa** | Missing: partly covered | [VDrift](https://github.com/VDrift/vdrift) | GPL-3.0 | Mac, Windows, Linux | [Stunt Rally](https://github.com/stuntrally/stuntrally3) | Measured tracks, real cars and fair online racing are missing. |
| **SimHub** | New, unproven | [RaceIQ](https://github.com/SpeedHQ/RaceIQ) (new) | AGPL-3.0 | Mac, Windows, Linux |  |  |
| **Euro Truck Simulator 2** | Missing: partly covered | [Rigs of Rods](https://github.com/RigsOfRods/rigs-of-rods) | GPL-3.0 | Windows, Linux |  | Rigs of Rods has trucks. Long roads, cities and jobs are missing. |
| **Farming Simulator** | New, unproven | [OpenAcre](https://github.com/OpenAcre-Project/OpenAcre) (new) | GPL-3.0 | Windows, Linux |  | OpenAcre is a very early game about living off a farm. |
| **Kerbal Space Program** | New, unproven | [Starwright](https://github.com/jsmith0475/Starwright) (new) | MIT | Web browser | [Orbiter](https://github.com/orbitersim/orbiter), [Open Space Program](https://github.com/TheOpenSpaceProgram/osp-magnum) (stopped) | Starwright does most of it in a browser, and started in November 2026. We are planning a desktop game, Kaputnik, at github.com/amiriteorg/kaputnik. |
| **GSPro and E6 Connect** | New, unproven | [OpenTee](https://github.com/naymid/opentee) (new) | MIT | Windows |  |  |
| **Algodoo and Interactive Physics** | Exists | [Step](https://github.com/KDE/step) | BSD | Windows, Linux |  |  |
| **Labster and Gizmos** | Missing: partly covered | [AfriLab](https://github.com/ghwmelite-dotcom/AfriLab) (new) | MIT | Web browser |  | AfriLab has 29 experiments and is new. PhET's lessons are free to use, but their current code is no longer public. ([source](https://github.com/phetsims/phet-info)) |
| **PTV Vissim and Aimsun** | Exists | [SUMO](https://github.com/eclipse-sumo/sumo) | EPL-2.0 | Mac, Windows, Linux | [MATSim](https://github.com/matsim-org/matsim-libs) |  |
| **Legion and MassMotion** | Missing: partly covered | [JuPedSim](https://github.com/PedestrianDynamics/jupedsim) | LGPL-3.0 | Mac, Windows, Linux |  | JuPedSim works out how a crowd moves. A window to draw the building in is missing. |
| **CarMaker and dSPACE ASM** | Missing: partly covered | [CARLA](https://github.com/carla-simulator/carla) | MIT | Windows, Linux | [esmini](https://github.com/esmini/esmini) |  |
| **Dymola and Simcenter Amesim** | Exists | [OpenModelica](https://github.com/OpenModelica/OpenModelica) | AGPL-3.0 | Mac, Windows, Linux |  |  |
| **Adams and RecurDyn** | Missing: partly covered | [Project Chrono](https://github.com/projectchrono/chrono) | BSD-3-Clause | Mac, Windows, Linux |  | Chrono works out how machines move. A window to draw them in is missing. |
| **LS-DYNA and Radioss** | New, unproven | [OpenCourant](https://github.com/OpenCourant/OpenCourant) (new) | AGPL-3.0 | Windows, Linux |  | Siemens closed OpenRadioss in October 2026. OpenCourant carries its code on. ([source](https://www.phoronix.com/news/openradioss-opencourant)) |
| **Ansys Fluent and STAR-CCM+** | Exists | [OpenFOAM](https://github.com/OpenFOAM/OpenFOAM-dev) | GPL-3.0 | Linux | [SU2](https://github.com/su2code/SU2) | Both work out the flow. Drawing and dividing up the model takes other tools. |
| **PyroSim and Pathfinder** | Missing: partly covered | [Fire Dynamics Simulator](https://github.com/firemodels/fds) | Public domain | Mac, Windows, Linux | [JuPedSim](https://github.com/PedestrianDynamics/jupedsim) | FDS works out how the fire spreads. A window to build the model in is missing. |
| **Cisco Modeling Labs and Packet Tracer** | Exists | [containerlab](https://github.com/srl-labs/containerlab) | BSD-3-Clause | Linux | [GNS3](https://github.com/GNS3/gns3-gui) | You need your own copies of the makers' software for some devices. |
| **Riverbed Modeler and QualNet** | Exists | [ns-3](https://gitlab.com/nsnam/ns-3-dev) | GPL-2.0 | Mac, Linux | [OMNeT++](https://github.com/omnetpp/omnetpp) (not open source) | OMNeT++ is free only for teaching and research. |
| **WaterGEMS and InfoWorks** | Missing: partly covered | [EPANET](https://github.com/OpenWaterAnalytics/EPANET) | MIT | Mac, Windows, Linux | [SWMM](https://github.com/USEPA/Stormwater-Management-Model) (stopped) | Both work out the pipes. Maps, water models of a whole city and live data are missing. |
| **MIKE and TUFLOW** | Exists | [ANUGA](https://github.com/anuga-community/anuga_core) | Apache-2.0 | Mac, Windows, Linux |  |  |
| **HOMER Pro** | Exists | [REopt](https://github.com/NatLabRockies/REopt.jl) | Apache-2.0 | Mac, Windows, Linux, Web browser | [PyPSA](https://github.com/PyPSA/PyPSA), [System Advisor Model](https://github.com/NatLabRockies/SAM) |  |
| **Stella and Vensim** | Exists | [Simlin](https://github.com/bpowers/simlin) | Apache-2.0 | Web browser | [PySD](https://github.com/SDXorg/pysd), [SDEverywhere](https://github.com/climateinteractive/SDEverywhere) |  |
| **Factory I/O and Emulate3D** | New, unproven | [Open Industry Project](https://github.com/Open-Industry-Project/Open-Industry-Project) (new) | MIT | Mac, Windows, Linux, Web browser |  |  |
| **NAUTIS and other ship bridge simulators** | Exists | [Bridge Command](https://github.com/bridgecommand/bc) | LGPL-2.0 | Mac, Windows, Linux |  |  |
| **Simbionix and other surgery simulators** | Missing: partly covered | [SOFA](https://github.com/sofa-framework/sofa) | LGPL-2.1 | Mac, Windows, Linux |  | SOFA is a toolkit for making them. |

## Data, maps and media libraries

| Paid tool | Status | Try first | Licence | Runs on | Others | Note |
| --- | --- | --- | --- | --- | --- | --- |
| **Google Maps Platform and Mapbox** | Missing: partly covered | [MapLibre](https://github.com/maplibre/maplibre-gl-js) | MIT | Web browser | [Valhalla](https://github.com/valhalla/valhalla), [Nominatim](https://github.com/osm-search/Nominatim), [Protomaps](https://github.com/protomaps/PMTiles) | Maps, routes and search exist separately. Traffic and place data do not. |
| **ArcGIS Pro** | Exists | [QGIS](https://github.com/qgis/QGIS) | GPL-2.0 | Mac, Windows, Linux |  |  |
| **Scopus and Web of Science** | Exists | [OpenAlex](https://github.com/ourresearch/openalex-walden) | MIT | Web browser |  |  |
| **SciFinder and Reaxys** | Missing: partly covered | [Open Reaction Database](https://github.com/open-reaction-database/ord-schema) | Apache-2.0 | Web browser |  | It holds a small part of the reactions the paid ones do. |
| **Westlaw and LexisNexis** | Missing: partly covered | [CourtListener](https://github.com/freelawproject/courtlistener) | AGPL-3.0 | Web browser |  | Decisions of courts in the United States are covered. Commentary and other countries aren't. |
| **Factiva and Nexis** | Missing: partly covered | [Media Cloud](https://github.com/mediacloud/web-search) | Apache-2.0 | Web browser |  | Media Cloud counts what the news writes about. The full articles are what people pay for. |
| **Statista** | Missing: partly covered | [Our World in Data](https://github.com/owid/etl) | MIT | Web browser |  | Health, energy, population and poverty are covered. Markets and companies aren't. |
| **Crunchbase and PitchBook** | Missing |  |  |  |  | We found only lists of company names. Who invested, and how much, is missing. |
| **CoStar and Zillow** | Missing |  |  |  |  | We found only tools that copy the paid sites. |
| **World-Check and Dow Jones Risk** | Missing: partly covered | [OpenSanctions](https://github.com/opensanctions/opensanctions) | MIT | Web browser |  | The code is open. Companies pay for the data. ([source](https://www.opensanctions.org/licensing/)) |
| **i2 Analyst's Notebook and Palantir Gotham** | Missing: partly covered | [Flowsint](https://github.com/flowsint/flowsint) | Apache-2.0 | Web browser | [OpenAleph](https://github.com/openaleph/openaleph) |  |
| **Socrata and Huwise** | Exists | [CKAN](https://github.com/ckan/ckan) | AGPL-3.0 | Web browser | [Datasette](https://github.com/simonw/datasette), [Dataverse](https://github.com/IQSS/dataverse) |  |
| **Getty Images and Shutterstock** | Missing: partly covered | [Openverse](https://github.com/WordPress/openverse) | MIT | Web browser |  | Openverse finds free pictures on many sites. New ones made to order are missing. |
| **Splice and Epidemic Sound** | Missing: partly covered | [Freesound](https://github.com/MTG/freesound) | AGPL-3.0 | Web browser |  | Freesound has sounds and short loops. Finished music for videos is missing. |
| **Adobe Fonts** | Exists | [Google Fonts](https://github.com/google/fonts) | OFL-1.1 | Mac, Windows, Linux, Web browser | [Fontsource](https://github.com/fontsource/fontsource) |  |
| **Noun Project and Flaticon** | Exists | [Lucide](https://github.com/lucide-icons/lucide) | MIT | Web browser | [Tabler Icons](https://github.com/tabler/tabler-icons), [Iconify](https://github.com/iconify/icon-sets) |  |
| **TurboSquid and Quixel Megascans** | Missing: partly covered | [BlenderKit](https://github.com/BlenderKit/Blendkit) | GPL-2.0 | Mac, Windows, Linux |  | BlenderKit has many free models, for Blender. Some of it is paid. |
| **Sketchfab and Thingiverse** | Exists | [Manyfold](https://github.com/manyfold3d/manyfold) | AGPL-3.0 | Web browser |  |  |
| **Gracenote** | Exists | [MusicBrainz](https://github.com/metabrainz/musicbrainz-server) | GPL-2.0 | Web browser |  |  |
| **Britannica and World Book** | Exists | [MediaWiki](https://github.com/wikimedia/mediawiki) | GPL-2.0 | Web browser | [Kiwix](https://github.com/kiwix/kiwix-desktop) | MediaWiki runs Wikipedia. Kiwix keeps a copy of it that you can read offline. |
| **AccuWeather and other weather services** | Exists | [Open-Meteo](https://github.com/open-meteo/open-meteo) | AGPL-3.0 | Linux, Web browser | [Pirate Weather](https://github.com/Pirate-Weather/pirateweather), [Bright Sky](https://github.com/jdemaeyer/brightsky) |  |
| **IQAir and BreezoMeter** | Missing: partly covered | [OpenAQ](https://github.com/openaq/openaq-api) | MIT | Web browser |  |  |
| **Flightradar24 and FlightAware** | Missing: partly covered | [tar1090](https://github.com/wiedehopf/tar1090) | GPL-2.0 | Web browser | [readsb](https://github.com/wiedehopf/readsb), [ADSB.lol](https://github.com/adsblol/api) (stopped) | Live planes and past flights are covered. Timetables and delays aren't. |
| **MarineTraffic and VesselFinder** | Missing: partly covered | [AIS-catcher](https://github.com/jvde-github/AIS-catcher) | GPL-3.0 | Mac, Windows, Linux |  | It hears ships near your own aerial. Those far out at sea need satellites. |
| **Citymapper and Moovit** | Exists | [Transitous](https://github.com/public-transport/transitous) | AGPL-3.0 | Web browser | [MOTIS](https://github.com/motis-project/motis), [OpenTripPlanner](https://github.com/opentripplanner/OpenTripPlanner) |  |
| **Google Street View** | Missing: partly covered | [Panoramax](https://gitlab.com/panoramax/server/api) | MIT | Web browser |  | Anyone can add pictures. Most so far are of France. |
| **Google Earth** | Missing: partly covered | [CesiumJS](https://github.com/CesiumGS/cesium) | Apache-2.0 | Web browser | [Marble](https://github.com/KDE/marble) | Sharp pictures of the whole world are the part that's missing. |
| **Google Earth Engine and Sentinel Hub** | Missing: partly covered | [Open Data Cube](https://github.com/opendatacube/datacube-core) | Apache-2.0 | Linux | [openEO](https://github.com/Open-EO/openeo-python-driver) | Both work through satellite pictures on your own servers. The ready store of pictures is missing. |
| **what3words** | Exists, short of people | [Open Location Code](https://github.com/google/open-location-code) (quiet) | Apache-2.0 | Mac, Windows, Linux, Web browser |  |  |
| **Loqate and Smarty** | Missing: partly covered | [OpenAddresses](https://github.com/openaddresses/openaddresses) | BSD-3-Clause | Web browser | [Photon](https://github.com/komoot/photon), [Pelias](https://github.com/pelias/pelias) (quiet), [libpostal](https://github.com/openvenues/libpostal) (stopped) | Finding an address works. Proof that post arrives there is missing. |
| **MaxMind GeoIP** | Missing: partly covered | [ip-location-db](https://github.com/sapics/ip-location-db) (paid parts) | PDDL and CC BY 4.0 | Web browser |  | It gathers free lists by country, city and network. The makers of the city list say their paid one is more exact. ([source](https://github.com/sapics/ip-location-db)) |
| **Nutritionix and Edamam** | Exists | [Open Food Facts](https://github.com/openfoodfacts/openfoodfacts-server) | AGPL-3.0 | iOS, Android, Web browser |  |  |
| **Opta and Sportradar** | Missing: partly covered | [football.json](https://github.com/openfootball/football.json) | CC0-1.0\* | Web browser |  | Football results only. Every pass and shot, live, is what people pay for. |

## Operating systems and platforms

| Paid tool | Status | Try first | Licence | Runs on | Others | Note |
| --- | --- | --- | --- | --- | --- | --- |
| **Microsoft Windows** | Exists | [Bazzite](https://github.com/ublue-os/bazzite) | Apache-2.0 | Its own device | [Linux Mint](https://github.com/linuxmint/cinnamon), [KDE Plasma](https://github.com/KDE/plasma-desktop), [ReactOS](https://github.com/reactos/reactos), [Wine](https://github.com/wine-mirror/wine) | These are Linux. Wine runs many Windows programs on it, but not all. |
| **macOS** | Exists | [Omarchy](https://github.com/omacom/omarchy) | MIT | Its own device | [elementary OS](https://github.com/elementary/os), [GNOME](https://gitlab.gnome.org/GNOME/gnome-shell), [Darling](https://github.com/darlinghq/darling), [Asahi Linux](https://github.com/AsahiLinux/asahi-installer) | Asahi puts Linux on some of Apple's own Macs. |
| **ChromeOS** | Exists | [Bluefin](https://github.com/ublue-os/bluefin) | Apache-2.0 | Its own device | [openFyde](https://github.com/openFyde/overlay-rpi4-openfyde) |  |
| **iOS and Google's Android** | Exists, falls short | [LineageOS](https://github.com/LineageOS/android) | Apache-2.0 | Its own device | [GrapheneOS](https://github.com/GrapheneOS/platform_manifest), [microG](https://github.com/microg/GmsCore), [Phosh](https://gitlab.gnome.org/World/Phosh/phosh), [Nura (was postmarketOS)](https://gitlab.nura.eco/nura/pmaports) | They run on certain phones. Some bank apps refuse to start on them. ([source](https://grapheneos.org/usage#banking-apps)) |
| **App Store and Google Play** | Missing: partly covered | [Obtainium](https://github.com/ImranR98/Obtainium) | GPL-3.0 | Android | [F-Droid](https://gitlab.com/fdroid/fdroidclient), [Accrescent](https://github.com/accrescent/accrescent), [Aurora Store](https://gitlab.com/AuroraOSS/AuroraStore), [Zapstore](https://github.com/zapstore/zapstore) | Open apps for Android are covered. Selling apps, and iPhones, aren't. |
| **CarPlay and Android Auto screens** | Exists | [Headunit Revived](https://github.com/andreknieriem/open-headunit) | AGPL-3.0 | Android | [OpenAuto](https://github.com/opencardev/openauto), [OpenDsh](https://github.com/openDsh/dash) (stopped) |  |
| **Microsoft Active Directory** | Exists | [FreeIPA](https://github.com/freeipa/freeipa) | GPL-3.0 | Linux | [Samba](https://github.com/samba-team/samba), [Univention](https://github.com/univention/univention-corporate-server), [Kanidm](https://github.com/kanidm/kanidm) |  |
| **Synology and QNAP storage** | Exists | [openmediavault](https://github.com/openmediavault/openmediavault) | GPL-3.0 | Web browser, Its own device | [TrueNAS](https://github.com/truenas/middleware), [Cockpit](https://github.com/cockpit-project/cockpit), [CasaOS](https://github.com/IceWhaleTech/CasaOS) (quiet) |  |
| **UniFi and other router software** | Exists | [OpenWrt](https://github.com/openwrt/openwrt) | GPL-2.0 | Its own device | [OpenWISP](https://github.com/openwisp/ansible-openwisp2) |  |
| **Cisco IOS and Junos** | Exists | [VyOS](https://github.com/vyos/vyos-build) | GPL-2.0 | Its own device | [SONiC](https://github.com/sonic-net/sonic-buildimage), [FRRouting](https://github.com/FRRouting/frr) | VyOS runs on ordinary computers. SONiC runs on certain data centre switches. |
| **VxWorks and QNX** | Exists | [Zephyr](https://github.com/zephyrproject-rtos/zephyr) | Apache-2.0 | Its own device | [FreeRTOS](https://github.com/FreeRTOS/FreeRTOS), [NuttX](https://github.com/apache/nuttx), [ThreadX](https://github.com/eclipse-threadx/threadx) |  |
| **AMI and Insyde firmware** | Missing: partly covered | [EDK II](https://github.com/tianocore/edk2) | BSD | Its own device | [coreboot](https://github.com/coreboot/coreboot) | coreboot replaces the start-up software on certain boards. |
| **Dell iDRAC and HPE iLO** | Missing: partly covered | [OpenBMC](https://github.com/openbmc/openbmc) | GPL-2.0 | Its own device |  | OpenBMC is for people who build servers. You can't easily put it on a Dell or an HPE. |
| **Amazon Web Services** | Missing: partly covered | [OpenStack](https://github.com/openstack/openstack) | Apache-2.0 | Linux, Web browser | [CloudStack](https://github.com/apache/cloudstack) | You run these on your own machines. Renting by the minute is what people pay for. |

## Smart home and TV

| Paid tool | Status | Try first | Licence | Runs on | Others | Note |
| --- | --- | --- | --- | --- | --- | --- |
| **Control4** | Exists | [Home Assistant](https://github.com/home-assistant/core) | Apache-2.0 | Mac, iOS, Android, Web browser, Its own device |  |  |
| **Ring and Nest Aware** | Exists | [Frigate](https://github.com/blakeblackshear/frigate) | MIT | Web browser | [ZoneMinder](https://github.com/ZoneMinder/zoneminder) |  |
| **Roon** | Exists | [Music Assistant](https://github.com/music-assistant/server) | Apache-2.0 | Web browser | [Lyrion Music Server](https://github.com/LMS-Community/slimserver), [Navidrome](https://github.com/navidrome/navidrome) | Playing in every room works. Roon's notes and credits for each album are missing. |
| **Plex Pass** | Exists | [Jellyfin](https://github.com/jellyfin/jellyfin) | GPL-2.0 | Mac, Windows, Linux, iOS, Android, Web browser |  |  |
| **SmartThings, Apple Home and Google Home** | Exists | [Home Assistant](https://github.com/home-assistant/core) | Apache-2.0 | Mac, iOS, Android, Web browser, Its own device | [Domoticz](https://github.com/domoticz/domoticz), [Gladys](https://github.com/GladysAssistant/Gladys), [ioBroker](https://github.com/ioBroker/ioBroker), [openHAB](https://github.com/openhab/openhab-distro), [Homebridge](https://github.com/homebridge/homebridge), [Matterbridge](https://github.com/Luligu/matterbridge) |  |
| **Alexa and Google Home speakers** | New, unproven | [Home Assistant Voice](https://github.com/esphome/home-assistant-voice-pe) | GPL-3.0 | Its own device | [OpenVoiceOS](https://github.com/OpenVoiceOS/ovos-core), [Willow](https://github.com/HeyWillow/willow) | Home Assistant sells a speaker for this and calls it a preview. ([source](https://www.home-assistant.io/voice-pe/)) |
| **IFTTT** | Exists | [Home Assistant](https://github.com/home-assistant/core) | Apache-2.0 | Mac, iOS, Android, Web browser, Its own device | [Node-RED](https://github.com/node-red/node-red) |  |
| **Tuya and Smart Life** | Exists | [Tasmota](https://github.com/arendst/Tasmota) | GPL-3.0 | Its own device | [ESPHome](https://github.com/esphome/esphome), [Tuya Local](https://github.com/make-all/tuya-local) | You put new software on the device. Some must be opened to do it. |
| **Philips Hue** | Exists | [Zigbee2MQTT](https://github.com/Koenkk/zigbee2mqtt) | GPL-3.0 | Mac, Windows, Linux, Web browser | [diyHue](https://github.com/diyhue/diyHue), [WLED](https://github.com/wled/WLED) |  |
| **Sonos** | Exists | [Snapcast](https://github.com/snapcast/snapcast) | GPL-3.0 | Mac, Windows, Linux, Android | [Music Assistant](https://github.com/music-assistant/server) | They play the same music in every room on speakers you already have. |
| **Apple TV, Roku and Fire TV** | Exists | [Kodi](https://github.com/xbmc/xbmc) | GPL-2.0 | Mac, Windows, Linux, iOS, Android | [LibreELEC](https://github.com/LibreELEC/LibreELEC.tv), [Plasma Bigscreen](https://github.com/KDE/plasma-bigscreen)\* | They play your own films well. Paid services such as Netflix are the weak side. |
| **Nest and ecobee thermostats** | Missing: partly covered | [OTGateway](https://github.com/Laxilef/OTGateway) | GPL-3.0 | Its own device | [Smart Thermostat](https://github.com/smeisner/smart-thermostat), [HestiaPi](https://github.com/HestiaPi/hestia-touch-openhab) (quiet) | OTGateway controls boilers that speak OpenTherm. A finished thermostat is missing. |
| **ADT and SimpliSafe** | Exists | [Alarmo](https://github.com/nielsfaber/alarmo) | Apache-2.0 | Web browser |  | It runs inside Home Assistant. Guards who come when it rings aren't included. |
| **Wyze and Reolink cameras** | Exists | [Thingino](https://github.com/themactep/thingino-firmware) | MIT | Its own device | [OpenIPC](https://github.com/OpenIPC/firmware) | They replace the software in certain cameras. |
| **Chamberlain myQ** | Exists | [ratgdo](https://github.com/ratgdo/homekit-ratgdo) | GPL-3.0 | Its own device |  |  |
| **August and Yale smart locks** | Missing: partly covered | [HomeKey-ESP32](https://github.com/rednblkx/HomeKey-ESP32) | MIT | Its own device | [UltraWideLock](https://github.com/ultrawidelock/ultrawidelock) (new) | Both are for people who build their own lock. A finished one is missing. |
| **Nanit and Owlet** | Missing: partly covered | [OpenBabyMonitor](https://github.com/lars-frogner/OpenBabyMonitor) (quiet) | GPL-3.0 | Web browser, Its own device |  | It sends sound and pictures, and its maker has little time for it. Watching breath and sleep is missing. |
| **Roborock and other robot vacuum apps** | Exists | [Valetudo](https://github.com/Hypfer/Valetudo) | Apache-2.0 | Web browser, Its own device |  | It cuts supported vacuums off from the maker's servers. Check that yours is on the list. ([source](https://valetudo.cloud/pages/general/supported-robots/)) |
| **Husqvarna Automower** | Missing: partly covered | [OpenMower (software)](https://github.com/ClemensElflein/open_mower_ros) | GPL-3.0 | Its own device | [Sunray](https://github.com/Ardumower/Sunray) | You rebuild a mower you buy, with this software. OpenMower's circuit boards may not be sold. ([source](https://github.com/ClemensElflein/OpenMower#license)) |
| **Rachio and Hunter sprinklers** | Exists | [OpenSprinkler](https://github.com/OpenSprinkler/OpenSprinkler-Firmware) | GPL-3.0 | Its own device |  |  |
| **Ambient Weather and Davis** | Exists | [WeeWX](https://github.com/weewx/weewx) | GPL-3.0 | Mac, Linux |  |  |
| **Sense and Emporia** | Exists | [emonCMS](https://github.com/emoncms/emoncms) | AGPL-3.0 | Android, Web browser |  |  |
| **Enphase and Hoymiles** | Missing: partly covered | [OpenDTU](https://github.com/tbnobody/OpenDTU) | GPL-2.0 | Its own device | [OpenEMS (energy)](https://github.com/OpenEMS/openems) | OpenDTU reads Hoymiles and two related makes. |
| **Tesla Powerwall** | Missing: partly covered | [evcc](https://github.com/evcc-io/evcc) | MIT | Mac, Windows, Linux, Web browser | [Battery-Emulator](https://github.com/dalathegreat/Battery-Emulator), [OpenEMS (energy)](https://github.com/OpenEMS/openems) | Battery-Emulator turns the battery of an old electric car into one for the house. A finished one is missing. |
| **Wallbox and ChargePoint Home** | Exists | [OpenEVSE](https://github.com/OpenEVSE/openevse_esp32_firmware) | GPL-3.0 | Web browser, Its own device | [evcc](https://github.com/evcc-io/evcc) |  |
| **KNX ETS** | New, unproven | [XKNX Editor](https://github.com/XKNX/xknx-editor) (new) | GPL-2.0 | Mac, Windows, Linux, Web browser | [Baccata](https://github.com/b0bs0n/baccata) (new) | Both are new and unfinished. |
| **Niagara Framework and Metasys** | Missing: partly covered | [OpenEMS (energy)](https://github.com/OpenEMS/openems) | AGPL-3.0 | Linux, Web browser | [VOLTTRON](https://github.com/VOLTTRON/volttron) | They read and control heating and power. Tools for the people who set up a whole building are missing. |

## VR, AR and smart glasses

| Paid tool | Status | Try first | Licence | Runs on | Others | Note |
| --- | --- | --- | --- | --- | --- | --- |
| **Meta Horizon OS and visionOS** | Missing: partly covered | [Stardust XR](https://github.com/StardustXR/server) | GPL-2.0 | Linux, VR headsets | [Monado](https://gitlab.freedesktop.org/monado/monado) | They run on a Linux computer that the headset is plugged into. Nothing finished replaces the software inside a headset. |
| **SteamVR** | Exists | [Monado](https://gitlab.freedesktop.org/monado/monado) | MIT | Windows, Linux, Android, VR headsets | [WiVRn](https://github.com/WiVRn/WiVRn), [xrizer](https://github.com/Supreeeme/xrizer), [OpenComposite](https://gitlab.com/znixian/OpenOVR) |  |
| **Virtual Desktop and Immersed** | Exists | [ALVR](https://github.com/alvr-org/ALVR) | MIT | Windows, Linux, VR headsets | [WiVRn](https://github.com/WiVRn/WiVRn), [WayVR](https://github.com/wayvr-org/wayvr) |  |
| **VRChat and Rec Room** | Exists | [Overte](https://github.com/overte-org/overte) | Apache-2.0 | Mac, Windows, Linux, VR headsets | [Hubs](https://github.com/Hubs-Foundation/hubs), [Vircadia](https://github.com/vircadia/vircadia-world) |  |
| **Vive Tracker and other body tracking** | Exists | [SlimeVR](https://github.com/SlimeVR/SlimeVR-Server) | Apache-2.0 | Mac, Windows, Linux, Android, VR headsets, Its own device |  |  |
| **Face and eye tracking for VR** | Missing: partly covered | [VRCFaceTracking](https://github.com/benaclejames/VRCFaceTracking) | Apache-2.0 | Windows, VR headsets | [EyeTrackVR](https://github.com/EyeTrackVR/EyeTrackVR) (not open source), [Project Babble](https://github.com/Project-Babble/Baballonia) (not open source) | EyeTrackVR and Babble may not be used for business, so they aren't open source. |
| **Meta Quest and Steam Frame** | Missing: partly covered |  |  |  | [Relativty](https://github.com/relativty/Relativty) (stopped), [North Star](https://github.com/leapmotion/ProjectNorthStar) (stopped), [HadesVR](https://github.com/HadesVR/HadesVR) (stopped) | You build these headsets yourself, and all three have stopped. |
| **MANUS and HaptX gloves** | Missing: partly covered |  |  |  | [LucidGloves](https://github.com/LucidVR/lucidgloves) (stopped) | You print and build them. The project has stopped. |
| **Gravity Sketch and ShapesXR** | Missing: partly covered | [Open Brush](https://github.com/icosa-foundation/open-brush) | Apache-2.0 | Mac, Windows, Linux, Android, VR headsets | [Open Blocks](https://github.com/icosa-foundation/open-blocks) | Painting and simple shapes work. Exact curves and working with others are missing. |
| **Vuforia and Wikitude** | New, unproven | [8th Wall](https://github.com/8thwall/8thwall) (new) | MIT | Mac, Windows, Linux, Web browser | [ViroReact](https://github.com/ReactVision/viro), [artoolkitX](https://github.com/artoolkitx/artoolkitx), [AR.js](https://github.com/AR-js-org/AR.js) (quiet), [MindAR](https://github.com/hiukim/mind-ar-js) (stopped) |  |
| **CenarioVR and other VR training** | Missing: partly covered | [A-Frame](https://github.com/aframevr/aframe) | MIT | VR headsets, Web browser | [StereoKit](https://github.com/StereoKit/StereoKit), [VR Builder](https://github.com/MindPort-GmbH/VR-Builder) |  |
| **Matterport** | Missing: partly covered | [SuperSplat](https://github.com/playcanvas/supersplat) | MIT | Web browser | [Pannellum](https://github.com/mpetroff/pannellum), [Photo Sphere Viewer](https://github.com/mistic100/Photo-Sphere-Viewer) | They show rooms you have already captured. Scanning a home and getting its floor plan is missing. |
| **Polycam and Luma AI** | Missing: partly covered | [SuperSplat](https://github.com/playcanvas/supersplat) | MIT | Web browser | [Brush](https://github.com/ArthurBrussee/brush), [OpenSplat](https://github.com/WebODM/OpenSplat), [Nerfstudio](https://github.com/nerfstudio-project/nerfstudio) (stopped) | They build the 3D scene on a computer. An app that scans with the phone is missing. |
| **XREAL and VITURE glasses software** | Exists | [Breezy Desktop](https://github.com/wheaney/breezy-desktop) | GPL-3.0 | Linux, VR headsets | [XR Linux Driver](https://github.com/wheaney/XRLinuxDriver) |  |
| **Ray-Ban Meta and Even Realities** | Missing: partly covered | [Omi](https://github.com/BasedHardware/omi) | MIT | Mac, iOS, Android, Web browser, Its own device | [MentraOS](https://github.com/Mentra-Community/MentraOS), [Frame](https://github.com/brilliantlabsAR/frame-codebase) (stopped) | MentraOS runs apps on several makes. Frame's design is open, and nobody has worked on it this year. |
| **TrackIR and Tobii Eye Tracker 5** | Exists | [opentrack](https://github.com/opentrack/opentrack) | ISC | Windows, Linux | [OpenFOV](https://github.com/epalosh/openfov) (new), [AITrack](https://github.com/AIRLegend/aitrack) (stopped) |  |

## Robots and drones

| Paid tool | Status | Try first | Licence | Runs on | Others | Note |
| --- | --- | --- | --- | --- | --- | --- |
| **RoboDK** | Missing: partly covered | [Webots](https://github.com/cyberbotics/webots) | Apache-2.0 | Mac, Windows, Linux |  | Simulating a robot works. Writing programs for real factory arms does not. |
| **CoppeliaSim and Isaac Sim** | Exists | [MuJoCo](https://github.com/google-deepmind/mujoco) | Apache-2.0 | Mac, Windows, Linux, Web browser | [Webots](https://github.com/cyberbotics/webots), [Gazebo](https://github.com/gazebosim/gz-sim), [Genesis](https://github.com/Genesis-Embodied-AI/genesis-world), [Newton](https://github.com/newton-physics/newton), [Drake](https://github.com/RobotLocomotion/drake), [PyBullet](https://github.com/bulletphysics/bullet3) (quiet) |  |
| **MoveIt Pro and Intrinsic Flowstate** | Missing: partly covered | [ROS 2](https://github.com/ros2/ros2) | Apache-2.0 | Windows, Linux | [Nav2](https://github.com/ros-navigation/navigation2), [MoveIt 2](https://github.com/moveit/moveit2) | The parts for moving arms and vehicles are there, for programmers. Building a task by hand on the screen is missing. |
| **Foxglove** | Exists | [PlotJuggler](https://github.com/PlotJuggler/PlotJuggler) | MPL-2.0 | Mac, Windows, Linux, Web browser | [Lichtblick](https://github.com/lichtblick-suite/lichtblick), [Rerun](https://github.com/rerun-io/rerun) |  |
| **Formant and MiR Fleet** | Missing: partly covered | [Viam](https://github.com/viamrobotics/rdk) | AGPL-3.0 | Mac, Windows, Linux | [Transitive](https://github.com/transitiverobotics/transitive), [Open-RMF](https://github.com/open-rmf/rmf) (quiet) |  |
| **Skild AI and other robot brains** | Missing: partly covered | [LeRobot](https://github.com/huggingface/lerobot) | Apache-2.0 | Mac, Windows, Linux | [openpi](https://github.com/Physical-Intelligence/openpi) | They teach one robot one job. A model that works on any robot is still research. |
| **Universal Robots and FANUC arms** | Missing: partly covered | [PAROL6](https://github.com/Source-Robotics/PAROL6-Desktop-robot-arm) | CERN-OHL-S-2.0 | Its own device | [Faze4](https://github.com/Source-Robotics/Faze4-Robotic-arm) (quiet), [Thor](https://github.com/AngelLM/Thor)\* (stopped) | These are small arms you print and build. A strong one that's safe beside people is missing. |
| **Franka and Kinova arms** | Exists | [SO-101](https://github.com/TheRobotStudio/SO-ARM100) | Apache-2.0 | Its own device | [OpenArm](https://github.com/enactic/openarm), [ALOHA](https://github.com/tonyzhaozh/aloha) (stopped) |  |
| **Boston Dynamics Spot and Unitree Go2** | Missing: partly covered | [OpenCat](https://github.com/PetoiCamp/OpenCat-Quadruped-Robot) | MIT | Mac, Windows, iOS, Android, Its own device | [Mini Pupper](https://github.com/mangdangroboticsclub/mini-pupper-ros) (quiet), [Open Dynamic Robot](https://github.com/open-dynamic-robot-initiative/open_robot_actuator_hardware) (stopped) | These are small robots for learning. One that carries things outdoors is missing. |
| **Figure, Optimus and Unitree G1** | New, unproven | [Roboto Origin](https://github.com/Roboparty/roboto_origin) (new) | GPL-3.0 | Its own device | [Asimov](https://github.com/asimovinc/asimov-1) (new), [Reachy Mini](https://github.com/pollen-robotics/reachy_mini), [Open Duck Mini](https://github.com/apirrone/Open_Duck_Mini) (quiet), [Berkeley Humanoid Lite](https://github.com/HybridRobotics/berkeley-humanoid-lite) (quiet), [ToddlerBot](https://github.com/hshi74/toddlerbot) (quiet) |  |
| **maxon and Elmo motor drives** | Exists | [moteus](https://github.com/mjbots/moteus) | Apache-2.0 | Its own device | [VESC](https://github.com/vedderb/bldc), [SimpleFOC](https://github.com/simplefoc/Arduino-FOC), [ODrive](https://github.com/odriverobotics/ODrive) (quiet) |  |
| **DJI drones** | Missing: partly covered | [ArduPilot](https://github.com/ArduPilot/ardupilot) | GPL-3.0 | Its own device | [PX4](https://github.com/PX4/PX4-Autopilot), [Betaflight](https://github.com/betaflight/betaflight), [ExpressLRS](https://github.com/ExpressLRS/ExpressLRS), [INAV](https://github.com/iNavFlight/inav) | They fly drones you put together yourself. One that's as easy as a DJI is missing. |
| **UgCS and DJI Pilot** | Exists | [QGroundControl](https://github.com/mavlink/qgroundcontrol) | Apache-2.0 | Mac, Windows, Linux, iOS, Android | [Mission Planner](https://github.com/ArduPilot/MissionPlanner), [ArduDeck](https://github.com/rubenCodeforges/ardudeck) (new) |  |
| **DroneDeploy and Pix4D** | Exists | [WebODM](https://github.com/WebODM/WebODM) | AGPL-3.0 | Mac, Windows, Linux, Web browser | [QGroundControl](https://github.com/mavlink/qgroundcontrol) |  |
| **DJI and HDZero video for drones** | Exists | [OpenHD](https://github.com/OpenHD/OpenHD) | GPL-3.0 | Its own device | [OpenIPC](https://github.com/OpenIPC/firmware) |  |
| **LEGO SPIKE and Mindstorms** | Exists | [Pybricks](https://github.com/pybricks/pybricks-micropython) | MIT | Web browser, Its own device |  | LEGO Education has retired SPIKE. Pybricks runs on its hubs. ([source](https://education.lego.com/en-us/products/lego-education-spike-prime-set/45678/)) |
| **Tesla Autopilot and Super Cruise** | Exists | [openpilot](https://github.com/commaai/openpilot) | MIT | Its own device |  | It steers and brakes in supported cars. You have to watch the road. ([source](https://github.com/commaai/openpilot)) |
| **Waymo and Mobileye** | Missing: partly covered | [Apollo](https://github.com/ApolloAuto/apollo) | Apache-2.0 | Linux | [Autoware](https://github.com/autowarefoundation/autoware) |  |
| **da Vinci surgical robot** | Missing: partly covered | [dVRK](https://github.com/jhu-dvrk/sawIntuitiveResearchKit) | MIT | Linux |  | It runs old da Vinci robots for research, never on people. |

## Electronics and power

| Paid tool | Status | Try first | Licence | Runs on | Others | Note |
| --- | --- | --- | --- | --- | --- | --- |
| **Altium Designer** | Exists | [KiCad](https://github.com/KiCad/kicad-source-mirror) | GPL-3.0 | Mac, Windows, Linux | [PCBCraft](https://github.com/tangency-labs/pcbcraft) (new), [Fritzing](https://github.com/fritzing/fritzing-app) |  |
| **OrCAD PSpice and Multisim** | Exists | [Qucs-S](https://github.com/ra3xdh/qucs_s) | GPL-2.0 | Mac, Windows, Linux |  |  |
| **HFSS and CST** | Missing: partly covered | [Meep](https://github.com/NanoComp/meep) | GPL-2.0 | Mac, Linux | [openEMS](https://github.com/thliebig/openEMS), [Palace](https://github.com/awslabs/palace) | The solvers exist. Drawing an antenna and reading the result in one app is missing. |
| **EPLAN Electric** | Exists | [QElectroTech](https://github.com/qelectrotech/qelectrotech-source-mirror) | GPL-2.0 | Mac, Windows, Linux |  |  |
| **Cadence and Synopsys** | Missing: partly covered | [Yosys](https://github.com/YosysHQ/yosys) | ISC | Mac, Windows, Linux | [OpenROAD](https://github.com/The-OpenROAD-Project/OpenROAD), [KLayout](https://github.com/KLayout/klayout), [Magic](https://github.com/RTimothyEdwards/magic), [Xschem](https://github.com/StefanSchippers/xschem) | A digital chip can be made with these on older processes. The newest ones, and one app for it all, are out of reach. |
| **Vivado and Quartus** | Missing: partly covered | [Yosys](https://github.com/YosysHQ/yosys) | ISC | Mac, Windows, Linux | [Icestudio](https://github.com/FPGAwars/icestudio), [nextpnr](https://github.com/YosysHQ/nextpnr) | It works for Lattice, Gowin and a few other chips. The large AMD and Intel ones need the maker's own tool. |
| **LabVIEW** | New, unproven | [Benchloom](https://github.com/criscrafter/benchloom) (new) | AGPL-3.0 | Windows, Linux | [LabFlow](https://github.com/AKamaly/LabFlow) (quiet, new), [MyLibreLab](https://github.com/MyLibreLab/MyLibreLab) | LabFlow opens files made in LabVIEW. It is made for the Mac, and nobody has tested its Windows version. Benchloom runs on Windows and calls itself early. |
| **CANoe and CANalyzer** | Exists | [EcuBus-Pro](https://github.com/ecubus/EcuBus-Pro) | Apache-2.0 | Mac, Windows, Linux | [SavvyCAN](https://github.com/collin80/SavvyCAN) |  |
| **Keil MDK and IAR** | Exists | [PlatformIO](https://github.com/platformio/platformio-core) | Apache-2.0 | Mac, Windows, Linux | [Embedded IDE](https://github.com/github0null/eide) |  |
| **Flux** | Exists | [atopile](https://github.com/atopile/atopile) | MIT | Mac, Windows, Linux | [tscircuit](https://github.com/tscircuit/tscircuit), [Kelvin](https://github.com/hridaya423/kelvin) (new) | tscircuit and atopile describe a board in code. Kelvin draws it. |
| **Proteus and Wokwi** | Exists | [SimulIDE](https://github.com/Arcachofo/SimulIDE-dev) | AGPL-3.0 | Mac, Windows, Linux | [CircuitJS](https://github.com/pfalstad/circuitjs1), [avr8js](https://github.com/wokwi/avr8js) |  |
| **Keysight ADS and AWR** | Missing: partly covered | [Qucs-S](https://github.com/ra3xdh/qucs_s) | GPL-2.0 | Mac, Windows, Linux | [scikit-rf](https://github.com/scikit-rf/scikit-rf), [openEMS](https://github.com/thliebig/openEMS) |  |
| **Ansys Lumerical and RSoft** | Missing: partly covered | [Meep](https://github.com/NanoComp/meep) | GPL-2.0 | Mac, Linux | [gdsfactory](https://github.com/gdsfactory/gdsfactory), [FDTDX](https://github.com/ymahlau/fdtdx) | The solvers exist, for programmers. |
| **SEGGER J-Link and TRACE32** | Exists | [probe-rs](https://github.com/probe-rs/probe-rs) | Apache-2.0 | Mac, Windows, Linux | [OpenOCD](https://github.com/openocd-org/openocd), [Black Magic Probe](https://github.com/blackmagic-debug/blackmagic) (stopped) |  |
| **Saleae Logic** | Exists, short of people | [LogicAnalyzer](https://github.com/gusmanb/logicanalyzer) (quiet) | GPL-3.0 | Mac, Windows, Linux, Its own device | [PulseView](https://github.com/sigrokproject/pulseview) (stopped) |  |
| **Tektronix and PicoScope** | Exists | [ThunderScope](https://github.com/EEVengers/ThunderScope) | MIT | Its own device | [HaasoscopePro](https://github.com/drandyhaas/HaasoscopePro), [OpenHantek](https://github.com/OpenHantek/OpenHantek6022), [ngscopeclient](https://github.com/ngscopeclient/scopehal-apps), [OpenOSC](https://github.com/bve/OpenOSC) (new) |  |
| **Keysight and Rohde & Schwarz network analysers** | Exists | [LibreVNA](https://github.com/jankae/LibreVNA) | GPL-3.0 | Mac, Windows, Linux, Its own device | [NanoVNA](https://github.com/ttrftech/NanoVNA) (stopped) |  |
| **USRP and other software radios** | Exists | [HackRF](https://github.com/greatscottgadgets/hackrf) | GPL-2.0 | Mac, Windows, Linux, Its own device | [GNU Radio](https://github.com/gnuradio/gnuradio), [SDR++](https://github.com/AlexandreRouma/SDRPlusPlus), [SDRangel](https://github.com/f4exb/sdrangel) |  |
| **Fluke multimeters** | Missing: partly covered | [HydraMeter](https://github.com/jduffy105/HydraMeter_0.4) (quiet) | CERN-OHL-S-2.0 | Its own device |  |  |
| **PLECS and PSIM** | Exists | [GeckoCIRCUITS](https://github.com/geckocircuits/GeckoCIRCUITS) | GPL-3.0 | Mac, Windows, Linux |  |  |
| **Ansys Motor-CAD and JMAG** | Missing: partly covered | [Pyleecan](https://github.com/Eomys/pyleecan) | Apache-2.0 | Mac, Windows, Linux | [xfemm](https://github.com/crobarcro/xfemm) |  |
| **GT-AutoLion and Battery Design Studio** | Exists | [PyBaMM](https://github.com/pybamm-team/PyBaMM) | BSD-3-Clause | Mac, Windows, Linux |  |  |
| **Capital and RapidHarness** | Missing: partly covered | [Harness Designer](https://github.com/HarnessDesigner/HarnessDesigner) | GPL-2.0 | Mac, Windows, Linux | [WireViz](https://github.com/wireviz/WireViz) (quiet) | WireViz draws a cable from a text file. |
| **ETAP and PSS/E** | Missing: partly covered | [PyPSA](https://github.com/PyPSA/PyPSA) | MIT | Mac, Windows, Linux | [pandapower](https://github.com/e2nIEE/pandapower), [PowSyBl](https://github.com/powsybl/powsybl-core), [OpenDSS](https://github.com/dss-extensions/DSS-Python) | They do the sums. Drawing a network and clicking through a study is missing. |
| **PSCAD and EMTP** | Missing: partly covered | [DPsim](https://github.com/sogno-platform/dpsim) | MPL-2.0 | Windows, Linux |  |  |
| **EasyPower and SKM PowerTools** | Missing: partly covered | [pandapower](https://github.com/e2nIEE/pandapower) | BSD | Mac, Windows, Linux |  | Short circuits are covered. Arc flash studies and their labels are missing. |

## Biology and medicine

| Paid tool | Status | Try first | Licence | Runs on | Others | Note |
| --- | --- | --- | --- | --- | --- | --- |
| **SnapGene** | New, unproven | [pStash](https://github.com/jameshyojaelee/pStash) (new) | MIT | Mac, Windows, Linux, Web browser | [GATC](https://github.com/ArchitektSpeer/GATC) (new), [UGENE](https://github.com/ugeneunipro/ugene), [OpenCloning](https://github.com/OpenCloning/OpenCloning) | Two plasmid editors from this year aim at all of it. |
| **Benchling** | Missing: partly covered | [eLabFTW](https://github.com/elabftw/elabftw) | AGPL-3.0 | Web browser | [SciNote](https://github.com/scinote-eln/scinote-web), [Chemotion ELN](https://github.com/ComPlat/chemotion_ELN), [pStash](https://github.com/jameshyojaelee/pStash) (new) | Notebooks are covered. Sequence design inside them is not. |
| **OsiriX MD** | Exists | [OHIF Viewer](https://github.com/OHIF/Viewers) | MIT | Web browser | [3D Slicer](https://github.com/Slicer/Slicer), [Weasis](https://github.com/nroduit/Weasis) |  |
| **Medidata Rave** | Exists | [LibreClinica](https://github.com/reliatec-gmbh/LibreClinica) | LGPL-3.0 | Web browser |  |  |
| **Clinic records (Athenahealth, SimplePractice)** | Exists | [OpenEMR](https://github.com/openemr/openemr) | GPL-3.0 | Web browser | [OpenMRS](https://github.com/openmrs/openmrs-core) |  |
| **Geneious and CLC Genomics** | Exists | [UGENE](https://github.com/ugeneunipro/ugene) | GPL-2.0 | Mac, Windows, Linux | [IGV](https://github.com/igvteam/igv), [JBrowse](https://github.com/GMOD/jbrowse-components) |  |
| **DNAnexus and BaseSpace** | Exists | [Nextflow](https://github.com/nextflow-io/nextflow) | Apache-2.0 | Mac, Linux | [Galaxy](https://github.com/galaxyproject/galaxy), [Snakemake](https://github.com/snakemake/snakemake) |  |
| **Imaris and arivis** | Exists | [napari](https://github.com/napari/napari) | BSD-3-Clause | Mac, Windows, Linux | [Fiji](https://github.com/fiji/fiji), [Cellpose](https://github.com/MouseLand/cellpose), [ilastik](https://github.com/ilastik/ilastik), [OMERO](https://github.com/ome/openmicroscopy), [WEBKNOSSOS](https://github.com/scalableminds/webknossos) |  |
| **Harmony and MetaXpress** | Exists | [CellProfiler](https://github.com/CellProfiler/CellProfiler) | BSD | Mac, Windows, Linux |  |  |
| **HALO and Visiopharm** | Exists | [QuPath](https://github.com/qupath/qupath) | GPL-3.0 | Mac, Windows, Linux |  |  |
| **MetaMorph and NIS-Elements** | Exists | [Micro-Manager](https://github.com/micro-manager/micro-manager) | BSD | Mac, Windows, Linux |  |  |
| **FlowJo and FCS Express** | Missing: partly covered | [FlowKit](https://github.com/whitews/FlowKit) | BSD-3-Clause | Mac, Windows, Linux | [EasyFlowQ](https://github.com/ym3141/EasyFlowQ) |  |
| **cryoSPARC** | Exists | [RELION](https://github.com/3dem/relion) | GPL-2.0 | Linux |  |  |
| **AlphaFold 3** | Exists | [OpenFold3](https://github.com/aqlaboratory/openfold-3) | Apache-2.0 | Linux | [Boltz](https://github.com/jwohlwend/boltz) (quiet), [Chai-1](https://github.com/chaidiscovery/chai-lab) (quiet), [ColabFold](https://github.com/sokrypton/ColabFold) |  |
| **Schrödinger and MOE** | Missing: partly covered | [RDKit](https://github.com/rdkit/rdkit) | BSD-3-Clause | Mac, Windows, Linux | [OpenMM](https://github.com/openmm/openmm), [GNINA](https://github.com/gnina/gnina), [GROMACS](https://github.com/gromacs/gromacs), [AutoDock Vina](https://github.com/forlilab/AutoDock-Vina) (quiet) | Each does one step, from the command line. One window that joins them is missing. |
| **PyMOL** | Exists | [Open-Source PyMOL](https://github.com/schrodinger/pymol-open-source) | PyMOL licence | Mac, Windows, Linux | [Mol*](https://github.com/molstar/molstar) |  |
| **Compound Discoverer and MassLynx** | Exists | [OpenMS](https://github.com/OpenMS/OpenMS) | BSD | Mac, Windows, Linux | [mzmine](https://github.com/mzmine/mzmine), [ProteoWizard](https://github.com/ProteoWizard/pwiz) |  |
| **BioRender** | Missing: partly covered | [Inkscape](https://gitlab.com/inkscape/inkscape) | GPL-2.0-or-later | Mac, Windows, Linux | [Bioicons](https://github.com/duerrsimon/bioicons) | Bioicons has the pictures and Inkscape draws. One app with both is missing. |
| **EthoVision and ANY-maze** | Exists | [DeepLabCut](https://github.com/DeepLabCut/DeepLabCut) | LGPL-3.0 | Mac, Windows, Linux | [BORIS](https://github.com/olivierfriard/BORIS), [SLEAP](https://github.com/talmolab/sleap), [Bonsai](https://github.com/bonsai-rx/bonsai), [AnimalTA](https://github.com/VioletteChiara/AnimalTA) |  |
| **pCLAMP and other nerve recording software** | Exists | [Open Ephys GUI](https://github.com/open-ephys/plugin-GUI) | GPL-3.0 | Mac, Windows, Linux | [Stimfit](https://github.com/neurodroid/stimfit), [SpikeInterface](https://github.com/SpikeInterface/spikeinterface) |  |
| **BESA and BrainVision Analyzer** | Exists | [MNE-Python](https://github.com/mne-tools/mne-python) | BSD-3-Clause | Mac, Windows, Linux | [EEGLAB](https://github.com/sccn/eeglab) |  |
| **Emotiv and other brainwave headsets** | Missing: partly covered | [OpenBCI](https://github.com/OpenBCI/OpenBCI_GUI) (quiet) | MIT | Mac, Windows, Linux |  |  |
| **Mimics** | Exists | [3D Slicer](https://github.com/Slicer/Slicer) | 3D Slicer License | Mac, Windows, Linux | [InVesalius](https://github.com/invesalius/invesalius3) |  |
| **exocad and 3Shape** | New, unproven | [Apex DentalCraft](https://github.com/amengarci/Apex-DentalCraft) (new) | GPL-3.0 | Mac, Windows, Linux |  |  |
| **Eclipse and RayStation** | Missing: partly covered | [matRad](https://github.com/e0404/matRad) | BSD | Mac, Windows, Linux | [PyRadPlan](https://github.com/e0404/pyRadPlan) | Both are for research and teaching, never for treating people. |
| **Epic and Oracle Health** | Missing: partly covered | [OpenMRS](https://github.com/openmrs/openmrs-core) | MPL-2.0 | Web browser | [Open Hospital](https://github.com/informatici/openhospital), [Bahmni](https://github.com/Bahmni/openmrs-module-bahmniapps) | They run smaller hospitals in many countries. A system for a large one is missing. |
| **Sectra and other X-ray archives** | Exists | [dcm4chee](https://github.com/dcm4che/dcm4chee-arc-light) | MPL-1.1 | Linux, Web browser | [Orthanc](https://github.com/jodogne/OrthancMirror) |  |
| **Rhapsody and Mirth Connect** | Exists | [Open Integration Engine](https://github.com/OpenIntegrationEngine/engine) | MPL-2.0 | Mac, Windows, Linux |  | NextGen closed Mirth Connect. This is its last open version, carried on. ([source](https://github.com/OpenIntegrationEngine/engine)) |
| **Dexcom and FreeStyle Libre apps** | Exists | [Nightscout](https://github.com/nightscout/cgm-remote-monitor) | AGPL-3.0 | Web browser | [xDrip](https://github.com/NightscoutFoundation/xDrip) |  |
| **Omnipod 5 and Control-IQ** | Exists | [Loop](https://github.com/LoopKit/Loop) | Apache-2.0 | iOS | [AndroidAPS](https://github.com/nightscout/AndroidAPS), [Trio](https://github.com/nightscout/Trio) | You build the app yourself, and it works with certain pumps. |
| **ResMed myAir** | Exists | [OSCAR](https://gitlab.com/CrimsonNape/OSCAR-code) | GPL-3.0 | Mac, Windows, Linux | [hms-cpap](https://github.com/hms-homelab/hms-cpap) (new) |  |
| **Phonak and Oticon hearing aids** | Missing: partly covered | [openMHA](https://github.com/HoerTech-gGmbH/openMHA) | AGPL-3.0 | Mac, Windows, Linux | [Tympan](https://github.com/Tympan/Tympan_Library) | Both are for research. One small enough to wear every day is missing. |
| **Butterfly iQ** | Missing: partly covered | [un0rick](https://github.com/kelu124/un0rick) (quiet) | GPL | Its own device |  | un0rick is a board for learning how ultrasound works. |
| **Raven Pro and Kaleidoscope** | Missing: partly covered | [OpenSoundscape](https://github.com/kitzeslab/opensoundscape) | MIT | Mac, Windows, Linux |  |  |

## Space and astronomy

| Paid tool | Status | Try first | Licence | Runs on | Others | Note |
| --- | --- | --- | --- | --- | --- | --- |
| **PixInsight** | Exists | [Siril](https://gitlab.com/free-astro/siril) | GPL-3.0 | Mac, Windows, Linux |  |  |
| **SkySafari and Starry Night** | Exists | [Stellarium](https://github.com/Stellarium/stellarium) | GPL-2.0 | Mac, Windows, Linux | [KStars](https://github.com/KDE/kstars), [Celestia](https://github.com/CelestiaProject/Celestia), [Gaia Sky](https://codeberg.org/gaiasky/gaiasky), [Cartes du Ciel](https://github.com/pchev/skychart) |  |
| **Digistar and other planetarium systems** | Exists | [Stellarium](https://github.com/Stellarium/stellarium) | GPL-2.0 | Mac, Windows, Linux | [OpenSpace](https://github.com/OpenSpace/OpenSpace) |  |
| **ASIAIR** | Exists | [INDI](https://github.com/indilib/indi) | LGPL-2.1 | Mac, Linux | [KStars](https://github.com/KDE/kstars) |  |
| **Sequence Generator Pro and Voyager** | Exists | [NINA](https://github.com/isbeorn/nina) | MPL-2.0 | Windows | [CCDciel](https://github.com/pchev/ccdciel), [PHD2](https://github.com/OpenPHDGuiding/phd2) |  |
| **MaxIm DL** | Exists | [CCDciel](https://github.com/pchev/ccdciel) | GPL-3.0 | Mac, Windows, Linux | [AstroImageJ](https://github.com/AstroImageJ/astroimagej) |  |
| **Seestar app** | Exists | [seestar_alp](https://github.com/smart-underworld/seestar_alp) | MIT | Mac, Windows, Linux, Web browser |  |  |
| **Celestron StarSense** | Exists | [PiFinder](https://github.com/brickbots/PiFinder) | GPL-3.0 | Its own device |  |  |
| **Star Adventurer and other telescope mounts** | Missing: partly covered | [OnStepX](https://github.com/hjd1964/OnStepX) | GPL-3.0 | Its own device | [OpenAstroTracker](https://github.com/OpenAstroTech/OpenAstroTracker) (not open source, stopped) | OnStepX is the controller for a mount you have. OpenAstroTracker is a whole one, and its licence forbids selling it. |
| **Alcor and other all-sky cameras** | Exists | [Allsky](https://github.com/AllskyTeam/allsky) | MIT | Web browser, Its own device | [RMS](https://github.com/CroatianMeteorNetwork/RMS) |  |
| **Ansys STK and FreeFlyer** | Exists, short of people | [GMAT](https://github.com/nasa/GMAT) (quiet) | Apache-2.0 | Mac, Windows, Linux | [Basilisk](https://github.com/AVSLab/basilisk), [Orekit](https://github.com/CS-SI/Orekit) |  |
| **Kratos and other satellite control rooms** | Exists | [Open MCT](https://github.com/nasa/openmct) | Apache-2.0 | Web browser | [Yamcs](https://github.com/yamcs/yamcs), [SatDump](https://github.com/SatDump/SatDump), [Gpredict](https://github.com/csete/gpredict), [SatNOGS](https://gitlab.com/librespacefoundation/satnogs/satnogs-client) |  |
| **Bright Ascension and other satellite flight software** | Exists | [F Prime](https://github.com/nasa/fprime) | Apache-2.0 | Mac, Linux | [cFS](https://github.com/nasa/cFS) |  |
| **RockSim** | Exists | [OpenRocket](https://github.com/openrocket/openrocket) | GPL-3.0 | Mac, Windows, Linux | [RocketPy](https://github.com/RocketPy-Team/RocketPy) |  |

## Gadgets, machines and lab gear

| Paid tool | Status | Try first | Licence | Runs on | Others | Note |
| --- | --- | --- | --- | --- | --- | --- |
| **Apple Watch and Wear OS** | Exists | [InfiniTime](https://github.com/InfiniTimeOrg/InfiniTime) | GPL-3.0 | Its own device | [PebbleOS](https://github.com/coredevices/PebbleOS), [Bangle.js](https://github.com/espruino/BangleApps), [AsteroidOS](https://github.com/AsteroidOS/asteroid) | These are simpler watches whose battery lasts for days. Calls, payments and most health sensors are missing. |
| **Oura Ring** | Missing: partly covered | [Colmi R02 client](https://github.com/tahnok/colmi_r02_client) (quiet) | MIT | Mac, Windows, Linux |  | It reads a cheap ring without the maker's app. An open ring is missing. |
| **Plaud and other recording pendants** | Exists | [Omi](https://github.com/BasedHardware/omi) | MIT | Mac, iOS, Android, Web browser, Its own device |  |  |
| **AirTag and Tile** | Exists, short of people | [OpenHaystack](https://github.com/seemoo-lab/openhaystack) (quiet) | AGPL-3.0 | Mac, Its own device |  |  |
| **goTenna and other radios without a network** | Exists | [Meshtastic](https://github.com/meshtastic/firmware) | GPL-3.0 | Mac, Windows, Linux, iOS, Android, Web browser, Its own device | [MeshCore](https://github.com/meshcore-dev/MeshCore), [Reticulum](https://github.com/markqvist/Reticulum) |  |
| **YubiKey** | Exists | [SoloKeys](https://github.com/solokeys/solo2) | Apache-2.0 | Mac, Windows, Linux, Its own device | [Nitrokey 3](https://github.com/Nitrokey/nitrokey-3-firmware) |  |
| **Ledger** | Exists | [Trezor](https://github.com/trezor/trezor-firmware) | GPL-3.0 | Mac, Windows, Linux, iOS, Android, Web browser, Its own device |  |  |
| **Kindle and Kobo software** | Exists | [KOReader](https://github.com/koreader/koreader) | AGPL-3.0 | Mac, Linux, Android, Its own device | [calibre](https://github.com/kovidgoyal/calibre), [Open Book](https://github.com/joeycastillo/The-Open-Book)\* (stopped) |  |
| **Freewrite** | Exists, short of people | [Zerowriter](https://github.com/zerowriter/zerowriter1) (quiet) | MIT | Its own device |  |  |
| **Music players such as the iPod and Walkman** | Exists | [Rockbox](https://github.com/Rockbox/rockbox) | GPL-2.0 | Its own device |  |  |
| **TI-84 and Casio graphing calculators** | New, unproven | [NeoCalculator](https://github.com/El-EnderJ/NeoCalculator) (new) | CERN-OHL-S-2.0 | Its own device | [NumWorks](https://github.com/numworks/epsilon) (not open source) | NumWorks shows its code and keeps all rights to it. NeoCalculator is a new one you build. |
| **MacBook and ThinkPad** | Missing: partly covered | [MNT Reform](https://source.mnt.re/reform/reform) | CERN-OHL-S-2.0 | Its own device |  | MNT Reform is open down to the circuit board. A fast one is missing. |
| **ZSA and Kinesis keyboards** | Exists | [QMK](https://github.com/qmk/qmk_firmware) | GPL-2.0 | Mac, Windows, Linux, Its own device | [Corne](https://github.com/foostan/crkbd)\*, [ZMK](https://github.com/zmkfirmware/zmk), [Vial](https://github.com/vial-kb/vial-qmk), [Kaleidoscope](https://github.com/keyboardio/Kaleidoscope) (stopped) |  |
| **Kensington and Logitech mice and trackballs** | Exists, short of people |  |  |  | [Ploopy Mouse](https://github.com/ploopyco/mouse) (stopped) |  |
| **Raritan and ATEN remote consoles** | Exists | [PiKVM](https://github.com/pikvm/pikvm) | GPL-3.0 | Web browser, Its own device | [JetKVM](https://github.com/jetkvm/kvm) |  |
| **RED and Blackmagic cameras** | Missing: partly covered | [AXIOM camera](https://github.com/apertus-open-source-cinema/axiom-firmware) (quiet) | GPL-3.0 | Its own device | [CinePi](https://github.com/cinepi/cinepi-raw) (stopped) | Both have stopped. |
| **GoPro** | Missing: partly covered | [Gyroflow](https://github.com/gyroflow/gyroflow) | GPL-3.0 | Mac, Windows, Linux, iOS, Android |  | Gyroflow makes shaky video steady. An open camera is missing. |
| **Garmin Edge and Wahoo** | Exists | [Pi Zero Bikecomputer](https://github.com/hishizuka/pizero_bikecomputer) | GPL-3.0 | Its own device |  |  |
| **TrackMan and Rapsodo** | Exists | [PiTrac](https://github.com/PiTracLM/PiTrac) | GPL-2.0 | Web browser, Its own device |  |  |
| **Fanatec and MOZA wheels** | Exists | [OpenFFBoard](https://github.com/Ultrawipf/OpenFFBoard) | MIT | Mac, Windows, Linux, Its own device |  |  |
| **MoTeC and Haltech** | Exists | [Speeduino](https://github.com/speeduino/speeduino) | GPL-2.0 | Its own device | [rusEFI](https://github.com/rusefi/rusefi) |  |
| **Moog and other synthesizers** | Exists | [Zynthian](https://github.com/zynthian/zynthian-ui) | GPL-3.0 | Its own device | [Mutable Instruments](https://github.com/pichenettes/eurorack) (quiet) |  |
| **Traeger and MEATER** | Exists | [PiFire](https://github.com/nebhead/PiFire) | MIT | Web browser, Its own device |  |  |
| **Breville and Decent espresso machines** | Missing: partly covered |  |  |  | [GaggiMate](https://github.com/jniebuhr/gaggimate) (not open source) | It adds a screen and controls to a Gaggia. Its licence forbids selling it, so it isn't open source. |
| **Eight Sleep** | Missing: partly covered | [free-sleep](https://github.com/throwaway31265/free-sleep) | MIT | Web browser, Its own device |  | It frees a Pod you already have from the maker's servers. |
| **Aura and Skylight frames** | Exists | [ImmichFrame](https://github.com/immichFrame/ImmichFrame) | GPL-3.0 | Web browser |  |  |
| **Neptune Apex** | Exists | [reef-pi](https://github.com/reef-pi/reef-pi) | Apache-2.0 | Web browser, Its own device |  |  |
| **Rise Gardens and other indoor gardens** | Exists | [Mycodo](https://github.com/kizniche/Mycodo) | GPL-3.0 | Web browser | [Farmbot](https://github.com/FarmBot/Farmbot-Web-App) |  |
| **Bambu Lab and Prusa 3D printers** | Exists, short of people | [Voron 2](https://github.com/VoronDesign/Voron-2) (quiet) | GPL-3.0 | Its own device | [Voron Trident](https://github.com/VoronDesign/Voron-Trident) (quiet), [Marlin](https://github.com/MarlinFirmware/Marlin), [Klipper](https://github.com/Klipper3d/klipper), [Sovol SV08](https://github.com/Sovol3d/SV08) (stopped) | You build a Voron from a kit. |
| **Bambu Cloud and SimplyPrint** | Exists | [OctoPrint](https://github.com/OctoPrint/OctoPrint) | AGPL-3.0 | Web browser | [Bambuddy](https://github.com/maziggy/bambuddy), [Mainsail](https://github.com/mainsail-crew/mainsail), [Fluidd](https://github.com/fluidd-core/fluidd), [FDM Monster](https://github.com/fdm-monster/fdm-monster) |  |
| **Mach4 and Centroid** | Exists | [FluidNC](https://github.com/bdring/FluidNC) | GPL-3.0 | Web browser, Its own device | [LinuxCNC](https://github.com/LinuxCNC/linuxcnc), [grblHAL](https://github.com/grblHAL/core), [CNCjs](https://github.com/cncjs/cncjs) |  |
| **Revopoint and EinScan** | Missing: partly covered | [OpenScan](https://github.com/OpenScan-org/OpenScan3) | GPL-3.0 | Its own device |  | OpenScan takes photos of small things on a turntable. A scanner you hold is missing. |
| **Juki and Neoden pick-and-place machines** | Exists | [LumenPnP](https://github.com/opulo-inc/lumenpnp) | CERN-OHL-W-2.0 | Mac, Windows, Linux, Its own device | [OpenPnP](https://github.com/openpnp/openpnp) |  |
| **Hakko and Weller soldering irons** | Exists | [IronOS](https://github.com/Ralim/IronOS) | GPL-3.0 | Its own device |  | IronOS is the software for several cheap irons. |
| **DesignaKnit** | Exists | [AYAB](https://github.com/AllYarnsAreBeautiful/ayab-desktop) | GPL-3.0 | Mac, Windows, Linux, Its own device |  |  |
| **Index and ViewPlus braille printers** | Exists | [BrailleRap](https://github.com/braillerap/BrailleRap) | CERN-OHL-P-2.0 | Its own device |  |  |
| **Hamilton and Tecan** | Exists | [Opentrons](https://github.com/Opentrons/opentrons) | Apache-2.0 | Mac, Windows, Linux, Its own device | [PyLabRobot](https://github.com/PyLabRobot/pylabrobot) |  |
| **Sartorius and Eppendorf bioreactors** | Exists | [Pioreactor](https://github.com/Pioreactor/pioreactor) | MIT | Web browser, Its own device |  |  |
| **Bio-Rad thermal cyclers** | Exists, short of people |  |  |  | [Pocket PCR](https://github.com/GaudiLabs/PocketPCR) (stopped) |  |
| **Zeiss and Olympus microscopes** | Missing: partly covered | [OpenFlexure Microscope](https://gitlab.com/openflexure/openflexure-microscope) | CERN-OHL-S-2.0 | Its own device |  | It is printed in 3D and suits a school or a field lab. A research microscope is missing. |
| **Harvard Apparatus syringe pumps** | Exists, short of people |  |  |  | [Poseidon](https://github.com/pachterlab/poseidon) (stopped) |  |
| **Ocean Optics spectrometers** | Missing: partly covered |  |  |  | [PySpectrometer](https://github.com/leswright1977/PySpectrometer2) (stopped) |  |
| **Awair and Airthings** | Exists | [AirGradient](https://github.com/Open-Air-Foundation/firmware-one-openair) | CC-BY-SA-4.0\* | Its own device | [Smart Citizen](https://github.com/fablabbcn/smartcitizen-kit-2x) |  |
| **Bird Buddy and Haikubox** | Missing: partly covered | [whoBIRD](https://github.com/woheller69/whoBIRD) | GPL-3.0 | Android | [BirdNET-Go](https://github.com/tphakala/birdnet-go) (not open source) | BirdNET-Go may not be used for business, so it isn't open source. |

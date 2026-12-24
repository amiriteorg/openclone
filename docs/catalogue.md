<!-- Written by scripts/catalogue.py from data/. Edit the data, not this page. -->

# Paid tools and their open alternatives

499 paid tools, checked against 1023 open projects.

| Status | Tools | Meaning |
| --- | --- | --- |
| Exists | 313 | An open project does the job and is at least a year old |
| Exists, falls short | 13 | An open project covers the job, but something people pay for is missing or worse |
| New, unproven | 87 | An open project does the job or aims to, but is new or unfinished |
| Exists, short of people | 6 | An open project does the job, but almost nobody works on it |
| Missing: paid parts only | 7 | The best project keeps some features for paying customers |
| Missing: partly covered | 67 | Open projects do some of the job |
| Missing | 6 | Nothing open found |

[method.md](method.md) explains how this is worked out and what nobody has tested.
[build-list.md](build-list.md) says what openclone should do about each gap.

Notes beside a project: *new* is under a year old, *quiet* had fewer than 12 commits in a year, *stopped* had none, *paid parts* and *not open source* are about the licence.

## Office and documents

| Paid tool | Status | Try first | Licence | Others | Note |
| --- | --- | --- | --- | --- | --- |
| **Microsoft 365** | Exists | [ONLYOFFICE Docs](https://github.com/ONLYOFFICE/DocumentServer) | AGPL-3.0 | [LibreOffice](https://github.com/LibreOffice/core), [Collabora Online](https://github.com/CollaboraOnline/online), [CryptPad](https://github.com/cryptpad/cryptpad), [WordCraft](https://github.com/storytold/wordcraft) (new), [GridCraft](https://github.com/storytold/gridcraft) (new), [DeckCraft](https://github.com/storytold/deckcraft) (new), [GenOffice](https://github.com/genspark-ai/genoffice) (paid parts, new) |  |
| **Google Workspace** | Exists | [Nextcloud](https://github.com/nextcloud/server) | AGPL-3.0 | [La Suite Docs](https://github.com/suitenumerique/docs), [CryptPad](https://github.com/cryptpad/cryptpad), [Collabora Online](https://github.com/CollaboraOnline/online) |  |
| **Adobe Acrobat Pro** | New, unproven | [KillerPDF](https://github.com/SteveTheKiller/KillerPDF) (new) | GPL-3.0 | [Stirling PDF](https://github.com/Stirling-Tools/Stirling-PDF) (paid parts), [PdfCraft](https://github.com/storytold/pdfcraft) (new), [BentoPDF](https://github.com/alam00000/bentopdf), [PDF Arranger](https://github.com/pdfarranger/pdfarranger), [Okular](https://github.com/KDE/okular), [Open PDF Studio](https://github.com/OpenAEC-Foundation/open-pdf-studio) (new) | KillerPDF edits the text in a PDF but has no Mac version. PdfCraft has one and calls itself alpha. |
| **DocuSign** | Exists | [DocuSeal](https://github.com/docusealco/docuseal) | AGPL-3.0 | [OpenSign](https://github.com/OpenSignLabs/OpenSign), [Documenso](https://github.com/documenso/documenso) (paid parts), [LibreSign](https://github.com/LibreSign/libresign) |  |
| **Typeform** | Exists | [HeyForm](https://github.com/heyform/heyform) | AGPL-3.0 | [Formbricks](https://github.com/formbricks/formbricks) (paid parts), [OpnForm](https://github.com/OpnForm/OpnForm) (paid parts), [LimeSurvey](https://github.com/LimeSurvey/LimeSurvey) |  |
| **SurveyMonkey** | Exists | [LimeSurvey](https://github.com/LimeSurvey/LimeSurvey) | GPL-2.0 | [HeyForm](https://github.com/heyform/heyform), [Formbricks](https://github.com/formbricks/formbricks) (paid parts) |  |
| **Microsoft Visio** | Exists | [draw.io](https://github.com/jgraph/drawio) | Apache-2.0 | [Excalidraw](https://github.com/excalidraw/excalidraw) |  |
| **Lucidchart** | Exists | [draw.io](https://github.com/jgraph/drawio) | Apache-2.0 | [Excalidraw](https://github.com/excalidraw/excalidraw) |  |
| **Microsoft Project** | Exists | [OpenProject](https://github.com/opf/openproject) | GPL-3.0 | [GanttProject](https://github.com/bardsoftware/ganttproject) |  |
| **Calendly** | Exists | [Cal.diy (was Cal.com)](https://github.com/calcom/cal.diy) | MIT | [Easy!Appointments](https://github.com/alextselegidis/easyappointments), [Rallly](https://github.com/lukevella/rallly) |  |
| **Doodle** | Exists | [Rallly](https://github.com/lukevella/rallly) | AGPL-3.0 |  |  |
| **Eventbrite** | Exists | [pretix](https://github.com/pretix/pretix) | AGPL-3.0 | [Hi.Events](https://github.com/HiEventsDev/Hi.Events) (paid parts) |  |
| **Gamma** | Exists | [Presenton](https://github.com/presenton/presenton) | Apache-2.0 | [reveal.js](https://github.com/hakimel/reveal.js), [ALLWEONE Presentation AI](https://github.com/allweonedev/presentation-ai) |  |
| **Grammarly** | New, unproven | [GemType](https://github.com/riponcm/GemType) (new) | GPL-3.0 | [Harper](https://github.com/Automattic/harper), [LanguageTool](https://github.com/languagetool-org/languagetool), [Meboki](https://github.com/mebokihq/meboki) (new) | GemType works everywhere you type and sends the text to Google. Meboki keeps it on your Mac. |
| **DeepL Pro** | Missing: partly covered | [LibreTranslate](https://github.com/LibreTranslate/LibreTranslate) | AGPL-3.0 |  | Translation quality is the gap. |
| **DocuWare and M-Files** | Exists | [Paperless-ngx](https://github.com/paperless-ngx/paperless-ngx) | GPL-3.0 |  |  |
| **Resume.io and Zety** | Exists | [Reactive Resume](https://github.com/reactive-resume/reactive-resume) | MIT |  |  |
| **MindManager and XMind** | Exists | [Freeplane](https://github.com/freeplane/freeplane) | GPL-2.0 |  |  |
| **Final Draft** | Exists | [Story Architect](https://github.com/story-apps/starc) | GPL-3.0 | [Beat](https://github.com/lmparppei/Beat), [Trelby](https://github.com/trelby/trelby) (stopped) | Beat is for the Mac only. Story Architect runs on Windows and Linux too. |

## Notes, wikis and writing

| Paid tool | Status | Try first | Licence | Others | Note |
| --- | --- | --- | --- | --- | --- |
| **Notion** | Exists | [Macro](https://github.com/macro-inc/macro) | AGPL-3.0 | [AFFiNE](https://github.com/toeverything/AFFiNE) (paid parts), [Docmost](https://github.com/docmost/docmost) (paid parts), [AppFlowy](https://github.com/AppFlowy-IO/AppFlowy) (paid parts, quiet), [Colanode](https://github.com/colanode/colanode), [SiYuan](https://github.com/siyuan-note/siyuan), [Trilium Notes](https://github.com/TriliumNext/Trilium), [Alexandrie](https://github.com/Smaug6739/Alexandrie), [APITable](https://github.com/apitable/apitable) (quiet), [Outline](https://github.com/outline/outline) (not open source), [Anytype](https://github.com/anyproto/anytype-ts) (not open source) | Macro is open throughout and joins documents to mail, tasks and calls. Colanode is still beta. |
| **Confluence** | Exists | [Wiki.js](https://github.com/requarks/wiki) | AGPL-3.0 | [BookStack](https://github.com/BookStackApp/BookStack), [XWiki](https://github.com/xwiki/xwiki-platform), [Docmost](https://github.com/docmost/docmost) (paid parts), [Outline](https://github.com/outline/outline) (not open source) |  |
| **Coda** | Missing: partly covered | [Grist](https://github.com/gristlabs/grist-core) | Apache-2.0 | [Macro](https://github.com/macro-inc/macro), [APITable](https://github.com/apitable/apitable) (quiet), [Docmost](https://github.com/docmost/docmost) (paid parts), [Baserow](https://github.com/baserow/baserow) (paid parts) | Documents and tables exist separately, not as one tool. |
| **Evernote** | Exists | [Joplin](https://github.com/laurent22/joplin) | AGPL-3.0 | [Notesnook](https://github.com/streetwriters/notesnook), [Trilium Notes](https://github.com/TriliumNext/Trilium) |  |
| **Microsoft OneNote** | New, unproven | [NoteCraft](https://github.com/AlienTechSoftware/notecraft) (new) | Apache-2.0 | [Joplin](https://github.com/laurent22/joplin), [Trilium Notes](https://github.com/TriliumNext/Trilium), [Xournal++](https://github.com/xournalpp/xournalpp) | NoteCraft aims at all of it and calls itself alpha. |
| **Obsidian Sync and Publish** | Exists | [Logseq](https://github.com/logseq/logseq) | AGPL-3.0 | [Trilium Notes](https://github.com/TriliumNext/Trilium), [Joplin](https://github.com/laurent22/joplin), [Zettlr](https://github.com/Zettlr/Zettlr), [SilverBullet](https://github.com/silverbulletmd/silverbullet) |  |
| **Goodnotes** | Exists, falls short | [Saber](https://github.com/saber-notes/saber) | GPL-3.0 | [Xournal++](https://github.com/xournalpp/xournalpp), [Rnote](https://github.com/flxzt/rnote) | Saber can't read your handwriting, so you can't search your notes. ([source](https://github.com/saber-notes/saber/issues/711)) |
| **Airtable** | Exists | [Teable](https://github.com/teableio/teable) | AGPL-3.0 | [APITable](https://github.com/apitable/apitable) (quiet), [Baserow](https://github.com/baserow/baserow) (paid parts), [NocoDB](https://github.com/nocodb/nocodb) (not open source), [Grist](https://github.com/gristlabs/grist-core) |  |
| **Scrivener** | Exists | [novelWriter](https://github.com/saga-soft/novelWriter) | GPL-3.0 | [Manuskript](https://github.com/olivierkes/manuskript) |  |
| **Overleaf Premium** | Exists | [Overleaf Community Edition](https://github.com/overleaf/overleaf) | AGPL-3.0 | [Typst](https://github.com/typst/typst) |  |
| **EndNote** | Exists | [Zotero](https://github.com/zotero/zotero) | AGPL-3.0 | [JabRef](https://github.com/JabRef/jabref) |  |
| **Quizlet Plus** | Exists | [Anki](https://github.com/ankitects/anki) | AGPL-3.0 |  |  |

## Email, chat and calls

| Paid tool | Status | Try first | Licence | Others | Note |
| --- | --- | --- | --- | --- | --- |
| **Slack** | Exists | [Zulip](https://github.com/zulip/zulip) | Apache-2.0 | [Rocket.Chat](https://github.com/RocketChat/Rocket.Chat) (paid parts), [Mattermost](https://github.com/mattermost/mattermost) (paid parts), [Element Web](https://github.com/element-hq/element-web) |  |
| **Microsoft Teams** | Exists | [Nextcloud](https://github.com/nextcloud/server) | AGPL-3.0 | [Jitsi Meet](https://github.com/jitsi/jitsi-meet), [Zulip](https://github.com/zulip/zulip), [Element Web](https://github.com/element-hq/element-web), [Macro](https://github.com/macro-inc/macro), [Nextcloud Talk](https://github.com/nextcloud/spreed) | Chat, calls, files and calendar in one place. Calls with many people need an extra server. |
| **Zoom** | Exists | [Jitsi Meet](https://github.com/jitsi/jitsi-meet) | Apache-2.0 | [BigBlueButton](https://github.com/bigbluebutton/bigbluebutton) |  |
| **Discord Nitro** | New, unproven | [Fluxer](https://github.com/fluxerapp/fluxer) (new) | AGPL-3.0 | [Element Web](https://github.com/element-hq/element-web), [Mumble](https://github.com/mumble-voip/mumble), [Stoat (was Revolt)](https://github.com/stoatchat/stoatchat), [Haven](https://github.com/ancsemi/Haven) (new) |  |
| **Superhuman** | Exists | [Macro](https://github.com/macro-inc/macro) | AGPL-3.0 | [Mailspring](https://github.com/Foundry376/Mailspring), [Thunderbird](https://github.com/thunderbird/thunderbird-desktop), [MailCraft](https://github.com/UCSLabs/mailcraft) (new), [Inbox Zero](https://github.com/elie222/inbox-zero) (paid parts) |  |
| **Microsoft Outlook** | Exists | [Thunderbird](https://github.com/thunderbird/thunderbird-desktop) | MPL-2.0 | [MailCraft](https://github.com/UCSLabs/mailcraft) (new), [Mailspring](https://github.com/Foundry376/Mailspring) |  |
| **Microsoft Exchange** | Exists | [mailcow](https://github.com/mailcow/mailcow-dockerized) | GPL-3.0 | [Stalwart](https://github.com/stalwartlabs/stalwart) (paid parts) |  |
| **Twilio** | Exists | [Somleng](https://github.com/somleng/somleng) | MIT | [Fonoster](https://github.com/fonoster/fonoster), [Asterisk](https://github.com/asterisk/asterisk), [jambonz](https://github.com/jambonz/jambonz-feature-server) | The software exists. Phone numbers still come from a carrier. |
| **Intercom** | Exists | [Quackback](https://github.com/QuackbackIO/quackback) | AGPL-3.0 | [OpenDesk](https://github.com/useopendesk/opendesk) (new), [Chatwoot](https://github.com/chatwoot/chatwoot) (paid parts), [Libredesk](https://github.com/abhinavxd/libredesk) |  |
| **Zendesk** | Exists | [Zammad](https://github.com/zammad/zammad) | AGPL-3.0 | [FreeScout](https://github.com/freescout-help-desk/freescout), [Frappe Helpdesk](https://github.com/frappe/helpdesk), [Libredesk](https://github.com/abhinavxd/libredesk), [Chatwoot](https://github.com/chatwoot/chatwoot) (paid parts) |  |
| **Loom** | Exists | [Cap](https://github.com/CapSoftware/Cap) | AGPL-3.0 | [OBS Studio](https://github.com/obsproject/obs-studio), [Screenity](https://github.com/alyssaxuu/screenity) |  |
| **WeTransfer Pro** | Exists | [Send](https://github.com/timvisee/send) | MPL-2.0 |  |  |

## Marketing, websites and publishing

| Paid tool | Status | Try first | Licence | Others | Note |
| --- | --- | --- | --- | --- | --- |
| **Mailchimp** | Exists | [listmonk](https://github.com/knadh/listmonk) | AGPL-3.0 | [Mautic](https://github.com/mautic/mautic), [Keila](https://github.com/pentacent/keila) |  |
| **SendGrid** | Exists | [Postal](https://github.com/postalserver/postal) | MIT | [Plunk](https://github.com/useplunk/plunk), [useSend](https://github.com/usesend/useSend) |  |
| **Customer.io** | Exists | [Mautic](https://github.com/mautic/mautic) | GPL-3.0 | [Dittofeed](https://github.com/dittofeed/dittofeed), [Laudspeaker](https://github.com/laudspeaker/laudspeaker) (paid parts, quiet) |  |
| **Courier** | Missing: paid parts only | [Novu](https://github.com/novuhq/novu) (paid parts) | MIT |  | Novu sends through every channel. Some features need a paid licence. |
| **HubSpot** | Missing: partly covered | [Krayin CRM](https://github.com/krayin/laravel-crm) | MIT | [Mautic](https://github.com/mautic/mautic), [EspoCRM](https://github.com/espocrm/espocrm), [Twenty](https://github.com/twentyhq/twenty) (paid parts) | Marketing and sales exist separately. Nothing joins them cleanly. |
| **Hootsuite and Buffer** | Exists | [Postiz](https://github.com/gitroomhq/postiz-app) | AGPL-3.0 | [Mixpost](https://github.com/inovector/mixpost) |  |
| **Linktree Pro** | Exists | [LinkStack](https://github.com/LinkStackOrg/LinkStack) | AGPL-3.0 |  |  |
| **Bitly** | Exists | [Kutt](https://github.com/thedevs-network/kutt) | MIT | [Shlink](https://github.com/getshlink/shlink), [Dub](https://github.com/dubinc/dub.link) (paid parts) |  |
| **Substack and Medium** | Exists | [Ghost](https://github.com/TryGhost/Ghost) | MIT |  |  |
| **Circle** | Exists | [Discourse](https://github.com/discourse/discourse) | GPL-2.0 | [NodeBB](https://github.com/NodeBB/NodeBB) |  |
| **Squarespace and Wix** | Exists | [WordPress](https://github.com/WordPress/WordPress) | GPL-2.0 | [GrapesJS](https://github.com/GrapesJS/grapesjs), [Silex](https://github.com/silexlabs/Silex), [Instatic](https://github.com/CoreBunch/Instatic) (new) |  |
| **Webflow** | New, unproven | [Webstudio](https://github.com/webstudio-is/webstudio) (paid parts) | AGPL-3.0 | [Instatic](https://github.com/CoreBunch/Instatic) (new), [GrapesJS](https://github.com/GrapesJS/grapesjs), [Silex](https://github.com/silexlabs/Silex) | Instatic is open and is from this year. Webstudio is older, and its animation engine is under a closed licence. ([source](https://github.com/webstudio-is/webstudio/blob/main/packages/sdk-components-animation/LICENSE)) |
| **Contentful** | Exists | [Payload](https://github.com/payloadcms/payload) | MIT | [Directus](https://github.com/directus/directus), [Strapi](https://github.com/strapi/strapi) (paid parts) |  |
| **Google Analytics 360** | Exists | [Umami](https://github.com/umami-software/umami) | MIT | [Plausible CE](https://github.com/plausible/analytics), [Matomo](https://github.com/matomo-org/matomo), [Rybbit](https://github.com/rybbit-io/rybbit) |  |
| **Hotjar and FullStory** | Exists | [Betterlytics](https://github.com/betterlytics/betterlytics) | AGPL-3.0 | [OpenReplay](https://github.com/openreplay/openreplay) (paid parts), [ClickStack](https://github.com/ClickHouse/ClickStack), [PostHog](https://github.com/PostHog/posthog) (paid parts) |  |
| **Mixpanel and Amplitude** | Exists | [Rybbit](https://github.com/rybbit-io/rybbit) | AGPL-3.0 | [OpenPanel](https://github.com/Openpanel-dev/openpanel), [PostHog](https://github.com/PostHog/posthog) (paid parts), [Matomo](https://github.com/matomo-org/matomo) |  |
| **Segment** | Exists | [Jitsu](https://github.com/jitsucom/jitsu) | MIT | [RudderStack](https://github.com/rudderlabs/rudder-server) (not open source) |  |
| **Semrush and Ahrefs** | New, unproven | [OpenSEO](https://github.com/every-app/open-seo) (new) | MIT | [SerpBear](https://github.com/towfiqi/serpbear) | The app is open. The search data behind it is still bought from a provider. |
| **Vimeo and Wistia** | Exists | [PeerTube](https://github.com/Chocobozzz/PeerTube) | AGPL-3.0 | [MediaCMS](https://github.com/mediacms-io/mediacms) |  |
| **Meetup** | Exists | [Mobilizon](https://framagit.org/kaihuri/mobilizon) | AGPL-3.0 |  |  |
| **Pendo and Appcues** | Missing: paid parts only | [Usertour](https://github.com/usertour/usertour) (paid parts) | MIT | [Flinders](https://github.com/tartanunicorn/flinders) (quiet, new) | Usertour does tours and checklists, and some features need a paid licence. Flinders is open and does tours only. |
| **Cookiebot** | Exists | [c15t](https://github.com/c15t/c15t) | Apache-2.0 | [Klaro](https://github.com/kiprotect/klaro) (stopped) |  |
| **Mentimeter and Slido** | Exists | [Claper](https://github.com/ClaperCo/Claper) | AGPL-3.0 | [ClassQuiz](https://github.com/mawoka-myblock/ClassQuiz) |  |
| **Optimizely and VWO** | Missing: paid parts only | [GrowthBook](https://github.com/growthbook/growthbook) (paid parts) | MIT |  |  |
| **Bynder and Brandfolder** | Exists | [Phraseanet](https://github.com/alchemy-fr/Phraseanet) | GPL-3.0 | [ResourceSpace](https://github.com/resourcespace/resourcespace) |  |
| **Yodeck and ScreenCloud** | Exists | [Anthias](https://github.com/Screenly/Anthias) | GPL-2.0 | [Xibo](https://github.com/xibosignage/xibo-cms) |  |
| **Brandwatch and Mention** | Missing: partly covered | [OpenMagpie](https://github.com/obris-dev/openmagpie) (paid parts, new) | Apache-2.0 |  | OpenMagpie collects posts from a command line. Charts, alerts and a screen to work in are missing. |
| **AppsFlyer and Branch** | Missing: partly covered | [LinkForty](https://github.com/LinkForty/core) | AGPL-3.0 |  | Links into an app are covered. Counting which advert led to an install is not. |

## Projects, tasks and time

| Paid tool | Status | Try first | Licence | Others | Note |
| --- | --- | --- | --- | --- | --- |
| **Jira** | Exists | [Plane](https://github.com/makeplane/plane) | AGPL-3.0 | [OpenProject](https://github.com/opf/openproject), [Huly](https://github.com/hcengineering/platform), [Redmine](https://github.com/redmine/redmine), [Taiga](https://github.com/taigaio/taiga-back) |  |
| **Linear** | Exists | [Plane](https://github.com/makeplane/plane) | AGPL-3.0 | [Huly](https://github.com/hcengineering/platform) |  |
| **Asana** | Exists | [OpenProject](https://github.com/opf/openproject) | GPL-3.0 | [Plane](https://github.com/makeplane/plane), [Leantime](https://github.com/Leantime/leantime), [Vikunja](https://github.com/go-vikunja/vikunja) |  |
| **monday.com** | Missing: partly covered | [OpenProject](https://github.com/opf/openproject) | GPL-3.0 | [Leantime](https://github.com/Leantime/leantime), [Worklenz](https://github.com/Worklenz/worklenz), [APITable](https://github.com/apitable/apitable) (quiet), [Baserow](https://github.com/baserow/baserow) (paid parts), [Focalboard](https://github.com/mattermost-community/focalboard) (paid parts, stopped) | The flexible board that anyone can reshape is missing. |
| **Trello Premium** | Exists | [WeKan](https://github.com/wekan/wekan) | MIT | [Kanboard](https://github.com/kanboard/kanboard), [Vikunja](https://github.com/go-vikunja/vikunja), [PLANKA](https://github.com/plankanban/planka) (not open source) |  |
| **ClickUp** | Exists | [Huly](https://github.com/hcengineering/platform) | EPL-2.0 | [Worklenz](https://github.com/Worklenz/worklenz), [Plane](https://github.com/makeplane/plane), [OpenProject](https://github.com/opf/openproject), [Kaneo](https://github.com/usekaneo/kaneo), [Tuff](https://github.com/usetuff/tuff) (new) |  |
| **Todoist Pro** | Exists | [Super Productivity](https://github.com/super-productivity/super-productivity) | MIT | [Vikunja](https://github.com/go-vikunja/vikunja) |  |
| **Toggl Track** | Exists | [solidtime](https://github.com/solidtime-io/solidtime) | AGPL-3.0 | [Kimai](https://github.com/kimai/kimai), [ActivityWatch](https://github.com/ActivityWatch/activitywatch) |  |
| **Harvest** | Exists | [Kimai](https://github.com/kimai/kimai) | AGPL-3.0 | [solidtime](https://github.com/solidtime-io/solidtime) |  |
| **Canny** | Exists | [Fider](https://github.com/getfider/fider) | AGPL-3.0 | [LogChimp](https://github.com/logchimp/logchimp) (paid parts) |  |
| **Atlassian Statuspage** | Exists | [Uptime Kuma](https://github.com/louislam/uptime-kuma) | MIT | [OpenStatus](https://github.com/openstatusHQ/openstatus), [Cachet](https://github.com/cachethq/cachet) (not open source), [Gatus](https://github.com/TwiN/gatus) |  |
| **Miro** | New, unproven | [HyCanvas](https://github.com/hyscaler/HyCanvas) (new) | AGPL-3.0 | [Excalidraw](https://github.com/excalidraw/excalidraw), [Drawnix](https://github.com/plait-board/drawnix), [WBO](https://github.com/lovasoa/whitebophir), [Nextcloud Whiteboard](https://github.com/nextcloud/whiteboard), [AFFiNE](https://github.com/toeverything/AFFiNE) (paid parts), [tldraw](https://github.com/tldraw/tldraw) (not open source) | HyCanvas has sticky notes, a timer and voting, and is a few months old. |

## Images and design

| Paid tool | Status | Try first | Licence | Others | Note |
| --- | --- | --- | --- | --- | --- |
| **Adobe Photoshop** | Exists, falls short | [Krita](https://github.com/KDE/krita) | GPL-3.0 | [GIMP](https://github.com/GNOME/gimp), [PhotoCraft](https://github.com/storytold/photocraft) (new), [Graphite](https://github.com/GraphiteEditor/Graphite) | GIMP can't edit in CMYK, the colours print shops use, and its adjustment layers aren't finished. Krita has both and is made for painting. ([source](https://developer.gimp.org/core/roadmap/)) |
| **Adobe Lightroom** | Exists | [darktable](https://github.com/darktable-org/darktable) | GPL-3.0 | [RawTherapee](https://github.com/RawTherapee/RawTherapee), [LightCraft](https://github.com/storytold/lightcraft) (new), [RapidRAW](https://github.com/CyberTimon/RapidRAW), [digiKam](https://invent.kde.org/graphics/digikam) |  |
| **Adobe Illustrator** | Exists, falls short | [Inkscape](https://gitlab.com/inkscape/inkscape) | GPL-2.0-or-later | [VectorCraft](https://github.com/storytold/vectorcraft) (new), [Graphite](https://github.com/GraphiteEditor/Graphite) | Inkscape can't export in CMYK, the colours print shops use. Version 1.5 is being tested with a new PDF engine. ([source](https://inkscape.org/learn/faq/)) |
| **Adobe InDesign** | Exists | [Scribus](https://github.com/scribusproject/scribus) | GPL-2.0-or-later | [DesignCraft](https://github.com/storytold/designcraft) (new) |  |
| **Figma** | Exists | [Penpot](https://github.com/penpot/penpot) | MPL-2.0 | [FigCraft](https://github.com/storytold/figcraft) (new) |  |
| **Canva Pro** | New, unproven | [Canvix](https://github.com/mir-ashiq/canvix) (new) | MIT | [HyCanvas](https://github.com/hyscaler/HyCanvas) (new), [Doory](https://github.com/shaongitbd/doory) (new), [Penpot](https://github.com/penpot/penpot), [Inkscape](https://gitlab.com/inkscape/inkscape) | Three young projects do this. None has the template library people pay Canva for. |
| **Procreate** | New, unproven | [Capy Canvas](https://github.com/capyatelier/capycanvas) (new) | Apache-2.0 | [Krita](https://github.com/KDE/krita) | Capy Canvas runs on the iPad and is a few months old. |
| **Snagit and CleanShot X** | Exists | [ShareX](https://github.com/ShareX/ShareX) | GPL-3.0 | [Flameshot](https://github.com/flameshot-org/flameshot), [ksnip](https://github.com/ksnip/ksnip) |  |
| **Topaz Gigapixel** | Exists | [Upscayl](https://github.com/upscayl/upscayl) | AGPL-3.0 | [QualityScaler](https://github.com/Djdefrag/QualityScaler), [Local Upscale](https://github.com/HerRei/local-upscale) (new), [chaiNNer](https://github.com/chaiNNer-org/chaiNNer) | Upscayl's rewrite is under way on a side branch. |
| **Midjourney** | Exists | [ComfyUI](https://github.com/Comfy-Org/ComfyUI) | GPL-3.0 | [InvokeAI](https://github.com/invoke-ai/InvokeAI) | The app is open. Each image model has its own licence. |
| **Glyphs and FontLab** | Exists, falls short | [FontForge](https://github.com/fontforge/fontforge) | GPL-3.0 | [Fontra](https://github.com/fontra/fontra) | FontForge can't make variable fonts. Fontra is built around them and still in development. ([source](https://github.com/fontforge/fontforge/issues/2882)) |
| **Aseprite** | Exists | [Pixelorama](https://github.com/Orama-Interactive/Pixelorama) | MIT | [LibreSprite](https://github.com/LibreSprite/LibreSprite) |  |
| **remove.bg** | Exists | [Rembg](https://github.com/danielgatis/rembg) | MIT |  | A command and a small server, not a polished app. |
| **CorelDRAW** | Exists, falls short | [Inkscape](https://gitlab.com/inkscape/inkscape) | GPL-2.0-or-later | [Scribus](https://github.com/scribusproject/scribus) | Inkscape can't export in CMYK, the colours print shops use. ([source](https://inkscape.org/learn/faq/)) |
| **Photo Mechanic and Aftershoot** | New, unproven | [Facet](https://github.com/ncoevoet/facet) (new) | MIT | [AfterFrame](https://github.com/YIWANG3/AfterFrame) (new), [PixCull](https://github.com/ChrisChen667788/pixcull) (new) |  |
| **Helicon Focus** | Exists | [Shine Stacker](https://github.com/lucalista/shinestacker) | LGPL-3.0 | [focus-stack](https://github.com/PetteriAimonen/focus-stack) (quiet) |  |
| **Clip Studio Paint** | Exists | [Krita](https://github.com/KDE/krita) | GPL-3.0 |  |  |
| **Electric Quilt** | Missing |  |  |  | Drawing quilt blocks, trying fabrics and printing the cutting plan. |

## 3D, texturing and games

| Paid tool | Status | Try first | Licence | Others | Note |
| --- | --- | --- | --- | --- | --- |
| **Adobe Substance 3D Painter** | Exists | [ArmorPaint](https://github.com/armory3d/armory) | Zlib | [TextureCraft](https://github.com/storytold/texturecraft) (new), [SubCraft](https://github.com/Aalzard/subcraft) (new), [Blender](https://github.com/blender/blender), [Material Maker](https://github.com/RodZill4/material-maker), [Ucupaint](https://github.com/ucupumar/ucupaint) | ArmorPaint is the finished one. TextureCraft works most like Painter and is a few months old. |
| **Adobe Substance 3D Designer** | Exists | [Material Maker](https://github.com/RodZill4/material-maker) | MIT | [MaterialCraft](https://github.com/storytold/materialcraft) (new), [Blender](https://github.com/blender/blender) |  |
| **Cleaning up AI-generated 3D models (Magics, Netfabb, Quad Remesher)** | New, unproven | [Meshwright Studio](https://github.com/GeekatplayStudio/Meshwright) (new) | MIT | [Blender](https://github.com/blender/blender), [meshoptimizer](https://github.com/zeux/meshoptimizer), [CGAL](https://github.com/CGAL/cgal), [MeshLab](https://github.com/cnr-isti-vclab/meshlab), [AutoRemesher](https://github.com/huxingyi/autoremesher), [trimesh](https://github.com/mikedh/trimesh), [Manifold](https://github.com/elalish/manifold), [PyMeshFix](https://github.com/pyvista/pymeshfix), [CurioMesh](https://github.com/CurioCrafter/CurioMesh), [Sculta](https://github.com/wrong-nebula/sculta) (new), [mesh-repair-mcp](https://github.com/alphadl/mesh-repair-mcp) (new), [MeshRight](https://github.com/Huzy85/MeshRight) (new), [PyMeshLab](https://github.com/cnr-isti-vclab/PyMeshLab) (quiet), [Instant Meshes](https://github.com/wjakob/instant-meshes) (stopped), [xatlas](https://github.com/jpcy/xatlas) (stopped), [QRemeshify](https://github.com/ksami/QRemeshify) (stopped), [QuadriFlow](https://github.com/hjwdzh/QuadriFlow) (stopped), [MeshLib](https://github.com/MeshInspector/MeshLib) (not open source) | Meshwright repairs, rebuilds, unwraps and re-textures in one app. It is made for Windows and has no smoothing step. |
| **Maya, 3ds Max and Cinema 4D** | Exists | [Blender](https://github.com/blender/blender) | GPL |  |  |
| **ZBrush** | New, unproven | [OxyBrush](https://github.com/crisprintsstuff/OxyBrush) (new) | Apache-2.0 | [Blender](https://github.com/blender/blender) | Very dense models and automatic retopology are behind. |
| **Houdini** | Missing: partly covered | [Blender](https://github.com/blender/blender) | GPL |  | Blender's node system covers a small part of it. |
| **Unity** | Exists, falls short | [Godot](https://github.com/godotengine/godot) | MIT | [GDevelop](https://github.com/4ian/GDevelop) | Games for PlayStation, Xbox and Switch go through another company until Godot's own route opens in 2027. ([source](https://godotengine.org/consoles/)) |
| **GameMaker** | Exists | [Godot](https://github.com/godotengine/godot) | MIT | [GDevelop](https://github.com/4ian/GDevelop) |  |
| **Meshy, Tripo and Rodin** | New, unproven | [Modly](https://github.com/lightningpixel/modly) (new) | MIT | [ComfyUI](https://github.com/Comfy-Org/ComfyUI), [TRELLIS.2](https://github.com/microsoft/TRELLIS.2) (quiet), [Hunyuan3D 2.1](https://github.com/Tencent-Hunyuan/Hunyuan3D-2.1) (not open source, quiet) | Runs on your own graphics card. Each model has its own licence. |
| **Marmoset Toolbag** | Missing: partly covered | [Blender](https://github.com/blender/blender) | GPL | [TextureCraft](https://github.com/storytold/texturecraft) (new) | Baking exists. Quick, good-looking presentation renders in one app do not. |
| **RizomUV** | Missing: partly covered | [Blender](https://github.com/blender/blender) | GPL | [xatlas](https://github.com/jpcy/xatlas) (stopped) | Unwrapping exists. Fast, tidy packing for artists is behind. |
| **V-Ray and Octane** | Exists | [LuxCoreRender](https://github.com/LuxCoreRender/LuxCore) | Apache-2.0 | [Cycles](https://github.com/blender/cycles), [Blender](https://github.com/blender/blender) |  |
| **Agisoft Metashape and RealityCapture** | Exists | [Meshroom](https://github.com/alicevision/Meshroom) | MPL-2.0 | [WebODM](https://github.com/WebODM/WebODM), [COLMAP](https://github.com/colmap/colmap) |  |
| **Move AI and Rokoko** | Exists | [FreeMoCap](https://github.com/freemocap/freemocap) | AGPL-3.0 |  |  |
| **Marvelous Designer and CLO** | New, unproven | [FashionCraft](https://github.com/opopina/fashioncraft) (new) | MIT | [Blender](https://github.com/blender/blender), [Seamly2D](https://github.com/FashionFreedom/Seamly2D) |  |
| **Character Creator** | Exists, short of people | [Blender](https://github.com/blender/blender) | GPL | [MakeHuman](https://github.com/makehumancommunity/makehuman) (stopped) |  |
| **Gaea and World Machine** | Exists | [Hesiod](https://github.com/ottolink-dev/Hesiod) | GPL-3.0 |  |  |
| **SpeedTree** | New, unproven | [Grove](https://github.com/opencodepers/grove) (new) | MIT | [Blender](https://github.com/blender/blender), [EZ-Tree](https://github.com/dgreenheck/ez-tree) | Grove adds wind and levels of detail, and is weeks old. |
| **Lumion, Enscape and Twinmotion** | Missing: partly covered | [Blender](https://github.com/blender/blender) | GPL | [Bonsai (IfcOpenShell)](https://github.com/IfcOpenShell/IfcOpenShell) | Blender renders buildings well. One-click scenes from a building model are missing. |
| **Spine** | Exists | [SkelForm](https://github.com/Retropaint/SkelForm) | GPL-3.0 | [Rigby2D](https://github.com/jaisurya-dev-art/rigby2d) (new) |  |
| **Live2D Cubism** | New, unproven | [Umamo](https://github.com/umamoorg/umamo) (new) | GPL-3.0 | [Iki](https://github.com/zeikar/iki) (new), [Inochi Creator](https://github.com/Inochi2D/inochi-creator) (stopped) | Umamo works with Live2D files. The young ones are busy, and Inochi Creator has paused. |
| **Rive** | New, unproven | [Lumetrope](https://github.com/thisisprabhat/lumetrope) (new) | MIT | [Lottie Open Studio](https://github.com/marciogranzotto/lottie-tools) (quiet) | Lumetrope makes Lottie animations that react to the user. It is months old. |
| **FMOD and Wwise** | Missing: partly covered | [Amplitude Audio SDK](https://github.com/AmplitudeAudio/sdk) | Apache-2.0 |  | The sound engine exists. The app where a sound designer builds the mix does not. |
| **PlayFab** | Exists | [Nakama](https://github.com/heroiclabs/nakama) | Apache-2.0 |  |  |
| **Roll20 and D&D Beyond** | Exists | [MapTool](https://github.com/RPTools/maptool) | AGPL-3.0 | [PlanarAlly](https://github.com/Kruptein/PlanarAlly), [Atlas VTT](https://github.com/atlas-vtt/atlas-vtt) (new) | The table is covered. The official rule books are sold separately. |
| **Inkarnate and Dungeondraft** | Missing: partly covered | [Fantasy Map Generator](https://github.com/Azgaar/Fantasy-Map-Generator) | MIT |  | It makes whole worlds by itself. Drawing your own town or dungeon with good artwork is missing. |

## CAD, engineering and making

| Paid tool | Status | Try first | Licence | Others | Note |
| --- | --- | --- | --- | --- | --- |
| **AutoCAD** | New, unproven | [Open CAD Studio](https://github.com/HakanSeven12/OpenCADStudio) (new) | GPL-3.0 | [CADCraft](https://github.com/storytold/cadcraft) (new), [FreeCAD](https://github.com/FreeCAD/FreeCAD), [LibreCAD](https://github.com/LibreCAD/LibreCAD), [QCAD](https://github.com/qcad/qcad) | Open CAD Studio reads and writes DWG. It is less than a year old. |
| **SolidWorks and Fusion** | Exists, falls short | [FreeCAD](https://github.com/FreeCAD/FreeCAD) | LGPL-2.1 | [SolidCraft](https://github.com/tangency-labs/solidcraft) (new), [OpenSCAD](https://github.com/openscad/openscad), [Chili3D](https://github.com/xiangechen/chili3d), [SolveSpace](https://github.com/solvespace/solvespace), [Dune 3D](https://github.com/dune3d/dune3d) | FreeCAD covers the ground. Rounding an edge can fail or crash it, because of the geometry engine underneath. ([source](https://github.com/FreeCAD/FreeCAD-documentation/blob/main/wiki/PartDesign_Fillet.md)) |
| **Revit** | New, unproven | [BIMCraft](https://github.com/IPedrax/BIMCraft) (new) | Apache-2.0 | [ConstructCraft](https://github.com/francisreboucas/constructcraft) (new), [FreeCAD](https://github.com/FreeCAD/FreeCAD), [Pascal Editor](https://github.com/pascalorg/editor), [Bonsai (IfcOpenShell)](https://github.com/IfcOpenShell/IfcOpenShell) |  |
| **SketchUp Pro** | New, unproven | [IngeTrazo](https://github.com/ingelibre/ingetrazo) (new) | GPL-3.0 | [SketchCraft](https://github.com/jasonsutter87/sketchcraft) (new), [FreeCAD](https://github.com/FreeCAD/FreeCAD), [Pascal Editor](https://github.com/pascalorg/editor), [Blender](https://github.com/blender/blender) | IngeTrazo opens SketchUp files. It is a few months old. |
| **Rhino** | New, unproven | [Serpentine3D](https://github.com/chisomobanzi/Serpentine3D) (new) | MIT | [FreeCAD](https://github.com/FreeCAD/FreeCAD), [Blender](https://github.com/blender/blender) |  |
| **Altium Designer** | Exists | [KiCad](https://github.com/KiCad/kicad-source-mirror) | GPL-3.0 | [PCBCraft](https://github.com/tangency-labs/pcbcraft) (new) |  |
| **Simplify3D** | Exists | [OrcaSlicer](https://github.com/OrcaSlicer/OrcaSlicer) | AGPL-3.0 | [PrusaSlicer](https://github.com/prusa3d/PrusaSlicer) |  |
| **Mastercam** | Missing: partly covered | [FreeCAD](https://github.com/FreeCAD/FreeCAD) | LGPL-2.1 | [Kiri:Moto](https://github.com/GridSpace/grid-apps) | Simple milling works in FreeCAD. Five-axis work and proven machine output are missing. |
| **LightBurn** | Exists | [MeerK40t](https://github.com/meerk40t/meerk40t) | MIT | [Rayforge](https://github.com/rayforge-org/rayforge) |  |
| **Wilcom EmbroideryStudio** | Exists | [Ink/Stitch](https://github.com/inkstitch/inkstitch) | GPL-3.0 |  |  |
| **Ansys, Abaqus and COMSOL** | New, unproven | [FieldCraft](https://github.com/tangency-labs/fieldcraft) (new) | Apache-2.0 | [OpenFOAM](https://github.com/OpenFOAM/OpenFOAM-dev), [Elmer FEM](https://github.com/ElmerCSC/elmerfem), [CalculiX](https://github.com/Dhondtguido/CalculiX) |  |
| **Bluebeam Revu** | New, unproven | [Open PDF Studio](https://github.com/OpenAEC-Foundation/open-pdf-studio) (new) | LGPL-3.0 |  |  |
| **Cricut Design Space and Silhouette Studio** | New, unproven | [StencilCraft](https://github.com/storytold/stencilcraft) (new) | Apache-2.0 | [Inkscape](https://gitlab.com/inkscape/inkscape), [Inkscape-Silhouette](https://github.com/fablabnbg/inkscape-silhouette) |  |
| **EPLAN Electric** | Exists | [QElectroTech](https://github.com/qelectrotech/qelectrotech-source-mirror) | GPL-2.0 |  |  |
| **Ignition and WinCC** | Exists | [FUXA](https://github.com/frangoteam/FUXA) | MIT |  |  |
| **TIA Portal and CODESYS** | Missing: partly covered | [Beremiz](https://github.com/beremiz/beremiz) | GPL-3.0 | [OpenPLC Editor](https://github.com/Autonomy-Logic/openplc-editor) | They program their own controllers, not Siemens or Rockwell ones. |
| **OrCAD PSpice and Multisim** | Exists | [Qucs-S](https://github.com/ra3xdh/qucs_s) | GPL-2.0 |  |  |
| **Aspen HYSYS** | Exists | [DWSIM](https://github.com/DanWBR/dwsim11) | GPL-3.0 |  |  |
| **ETABS and STAAD.Pro** | Missing: partly covered | [PyNite](https://github.com/JWock82/Pynite) | MIT | [CalculiX](https://github.com/Dhondtguido/CalculiX) | The maths exists. Building codes and a friendly app do not. |
| **Gerber AccuMark** | Exists | [Seamly2D](https://github.com/FashionFreedom/Seamly2D) | GPL-3.0 |  |  |

## Factories, quality and electronics

| Paid tool | Status | Try first | Licence | Others | Note |
| --- | --- | --- | --- | --- | --- |
| **Primavera P6** | Exists | [LibrePlan](https://github.com/LibrePlan/libreplan) | AGPL-3.0 | [OpenProject](https://github.com/opf/openproject), [GanttProject](https://github.com/bardsoftware/ganttproject) |  |
| **SolidWorks PDM and Windchill** | New, unproven | [EasyPDM](https://github.com/pawelcel/EasyPDM) (new) | MIT | [OdooPLM](https://github.com/OmniaGit/odooplm), [DocDokuPLM](https://github.com/docdoku/docdoku-plm) (stopped) | EasyPDM works with SolidWorks and FreeCAD and is a few months old. DocDokuPLM did more and stopped in 2021. |
| **Plex and Tulip** | New, unproven | [Carbon](https://github.com/crbnos/carbon) (paid parts) | AGPL-3.0 | [OpenMES](https://github.com/Mes-Open/OpenMes) (new) | Carbon runs planning, the shop floor and quality, with some paid parts. OpenMES is open throughout and new. |
| **MasterControl and Greenlight Guru** | Exists, short of people | [OpenQMS.net](https://github.com/C-realize/OpenQMS) (quiet) | AGPL-3.0 | [Carbon](https://github.com/crbnos/carbon) (paid parts) |  |
| **UpKeep and Fiix** | Missing: paid parts only | [Atlas CMMS](https://github.com/Grashjs/cmms) (paid parts) | AGPL-3.0 |  | Atlas CMMS has web and phone apps. Its advanced features need a paid key. |
| **IBM DOORS and Jama** | Exists | [StrictDoc](https://github.com/strictdoc-project/strictdoc) | Apache-2.0 | [Doorstop](https://github.com/doorstop-dev/doorstop) |  |
| **Enterprise Architect and Cameo** | Exists | [Gaphor](https://github.com/gaphor/gaphor) | Apache-2.0 | [Capella](https://github.com/eclipse-capella/capella), [SysON](https://github.com/eclipse-syson/syson) |  |
| **AnyLogic and FlexSim** | Exists | [JaamSim](https://github.com/jaamsim/jaamsim) | Apache-2.0 | [salabim](https://github.com/salabim/salabim) (quiet) |  |
| **RoboDK** | Missing: partly covered | [Webots](https://github.com/cyberbotics/webots) | Apache-2.0 |  | Simulating a robot works. Writing programs for real factory arms does not. |
| **Geomagic Design X** | New, unproven | [mesh2cad](https://github.com/emirmrkaljevic/mesh2cad) (new) | MIT | [FreeCAD](https://github.com/FreeCAD/FreeCAD), [CloudCompare](https://github.com/CloudCompare/CloudCompare), [Detessellate](https://github.com/DesignWeaver3D/Detessellate) | Turns a 3D scan back into an editable CAD part. mesh2cad finds simple shapes only. |
| **PolyWorks and GOM Inspect** | Missing: partly covered | [CloudCompare](https://github.com/CloudCompare/CloudCompare) | GPL-2.0 |  | Comparing a scan with a drawing works. Tolerances and inspection reports do not. |
| **Moldflow** | Missing: partly covered |  |  | [openInjMoldSim](https://github.com/krebeljk/openInjMoldSim) (stopped) | The one project stopped in 2021. Its authors call it too awkward for normal industrial use. ([source](https://github.com/krebeljk/openInjMoldSim)) |
| **Zemax and CODE V** | Exists | [Optiland](https://github.com/optiland/optiland) | MIT |  |  |
| **HFSS and CST** | Missing: partly covered | [Meep](https://github.com/NanoComp/meep) | GPL-2.0 | [openEMS](https://github.com/thliebig/openEMS), [Palace](https://github.com/awslabs/palace) | The solvers exist. Drawing an antenna and reading the result in one app is missing. |
| **Cadence and Synopsys** | Missing: partly covered | [Yosys](https://github.com/YosysHQ/yosys) | ISC | [OpenROAD](https://github.com/The-OpenROAD-Project/OpenROAD), [KLayout](https://github.com/KLayout/klayout), [Magic](https://github.com/RTimothyEdwards/magic), [Xschem](https://github.com/StefanSchippers/xschem) | A digital chip can be made with these on older processes. The newest ones, and one app for it all, are out of reach. |
| **Vivado and Quartus** | Missing: partly covered | [Yosys](https://github.com/YosysHQ/yosys) | ISC | [Icestudio](https://github.com/FPGAwars/icestudio), [nextpnr](https://github.com/YosysHQ/nextpnr) | It works for Lattice, Gowin and a few other chips. The large AMD and Intel ones need the maker's own tool. |
| **LabVIEW** | New, unproven | [Benchloom](https://github.com/criscrafter/benchloom) (new) | AGPL-3.0 | [LabFlow](https://github.com/AKamaly/LabFlow) (quiet, new), [MyLibreLab](https://github.com/MyLibreLab/MyLibreLab) | LabFlow opens files made in LabVIEW. It is made for the Mac, and nobody has tested its Windows version. Benchloom runs on Windows and calls itself early. |
| **CANoe and CANalyzer** | Exists | [EcuBus-Pro](https://github.com/ecubus/EcuBus-Pro) | Apache-2.0 | [SavvyCAN](https://github.com/collin80/SavvyCAN) |  |
| **Keil MDK and IAR** | Exists | [PlatformIO](https://github.com/platformio/platformio-core) | Apache-2.0 | [Embedded IDE](https://github.com/github0null/eide) |  |
| **Civil 3D** | Missing: partly covered | [FreeCAD](https://github.com/FreeCAD/FreeCAD) | LGPL-2.1 | [CorridorRoad](https://github.com/ganadara135/CorridorRoad) (new) | CorridorRoad is one person's young add-on for FreeCAD. Roads, drains, earthworks and plans in one tool are missing. |
| **AGi32** | Missing: partly covered | [Radiance](https://github.com/LBNL-ETA/Radiance) | Radiance Software License 2.0 |  | The light calculation is covered. An app that a lighting planner can use is missing. |
| **Carrier HAP and IES VE** | Exists | [OpenStudio](https://github.com/NatLabRockies/OpenStudio) | BSD | [EnergyPlus](https://github.com/NatLabRockies/EnergyPlus) |  |
| **SigmaNEST** | Exists | [Deepnest](https://github.com/deepnest-next/deepnest) | MIT | [Nestbolt](https://github.com/skulitom/Nestbolt) (new) |  |
| **Cabinet Vision** | New, unproven | [dowel-craft](https://github.com/shoman4eg/dowelcraft) (new) | MIT | [Morti](https://github.com/torusservices/morti-app) (new) |  |
| **BarTender and NiceLabel** | Exists | [gLabels](https://github.com/j-evins/glabels-qt) | GPL-3.0 | [ZPLab](https://github.com/u8array/ZPLab) (new) |  |
| **i1Profiler** | Exists | [DisplayCAL](https://github.com/eoyilmaz/displaycal-py3) | GPL-3.0 |  |  |
| **ONYX and Caldera** | Missing |  |  |  | Driving a large printer: colour, tiling, cut lines and ink use. |

## Video

| Paid tool | Status | Try first | Licence | Others | Note |
| --- | --- | --- | --- | --- | --- |
| **Adobe Premiere Pro** | Exists, falls short | [Shotcut](https://github.com/mltframework/shotcut) | GPL-3.0 | [Kdenlive](https://github.com/KDE/kdenlive), [FilmCraft](https://github.com/storytold/filmcraft) (new), [Olive](https://github.com/olive-editor/olive) (stopped) | Colour deeper than 8 bits, and playback on the graphics card throughout, are still on Kdenlive's plan. ([source](https://kdenlive.org/roadmap/)) |
| **Adobe After Effects** | New, unproven | [EffectCraft](https://github.com/storytold/effectcraft) (new) | Apache-2.0 | [Blender](https://github.com/blender/blender), [Natron](https://github.com/NatronGitHub/Natron), [Synfig](https://github.com/synfig/synfig), [Friction](https://github.com/friction2d/friction), [Beutl](https://github.com/b-editor/beutl) |  |
| **CapCut Pro** | New, unproven | [OpenReel Video](https://github.com/Augani/openreel-video) (new) | MIT | [OpenCut](https://github.com/OpenCut-app/OpenCut), [Concat](https://github.com/jub0t/Concat) (new), [Shotcut](https://github.com/mltframework/shotcut), [Kdenlive](https://github.com/KDE/kdenlive) | OpenReel does captions and recording. OpenCut is being rewritten. Phone apps are missing. |
| **Descript** | Missing: partly covered | [TalkCut](https://github.com/iamspyder/talkcut) (quiet, new) | MIT | [Rescript](https://github.com/wassgha/rescript) (not open source, new), [Pireel](https://github.com/pireel/pireel) (new), [audapolis](https://github.com/bugbakery/audapolis) (quiet), [CutScript](https://github.com/DataAnts-AI/CutScript) (quiet, new) | TalkCut is months old. Rescript forbids business use. |
| **Camtasia** | New, unproven | [OpenReel Video](https://github.com/Augani/openreel-video) (new) | MIT | [OBS Studio](https://github.com/obsproject/obs-studio), [Screenity](https://github.com/alyssaxuu/screenity), [OpenScreen](https://github.com/getopenscreen/openscreen), [Kdenlive](https://github.com/KDE/kdenlive), [ScreenArc](https://github.com/tamnguyenvan/screenarc) |  |
| **Screen Studio** | Exists | [OpenScreen](https://github.com/getopenscreen/openscreen) | MIT | [Cap](https://github.com/CapSoftware/Cap) |  |
| **Riverside** | New, unproven | [Tapry](https://github.com/tapry/tapry) (new) | AGPL-3.0 | [VDO.Ninja](https://github.com/steveseguin/vdo.ninja), [Ennuicastr](https://github.com/ennuicastr/ennuicastr) (quiet) | Tapry records each guest on their own machine. One person has built it in weeks. |
| **Wirecast and vMix** | Exists | [OBS Studio](https://github.com/obsproject/obs-studio) | GPL-2.0 |  |  |
| **StreamYard** | New, unproven | [CastDeck Local](https://github.com/aloproducao2/castdeck-local) (new) | AGPL-3.0 | [streamFree](https://github.com/iamvinbas/streamFree) (new), [OBS Studio](https://github.com/obsproject/obs-studio), [Owncast](https://github.com/owncast/owncast), [VDO.Ninja](https://github.com/steveseguin/vdo.ninja) | Both invite guests by link and stream to several sites at once, from your own computer. They are months old. |
| **Nuke** | Exists, falls short | [Natron](https://github.com/NatronGitHub/Natron) | GPL-2.0 | [Blender](https://github.com/blender/blender) | Natron is being worked on again, but its last release was in 2022. ([source](https://natrongithub.github.io/)) |
| **Toon Boom Harmony** | Exists | [OpenToonz](https://github.com/opentoonz/opentoonz) | BSD | [AniCraft](https://github.com/storytold/anicraft) (new), [Synfig](https://github.com/synfig/synfig) |  |
| **Topaz Video** | Exists | [REAL Video Enhancer](https://github.com/TNTwise/REAL-Video-Enhancer) | AGPL-3.0 | [Video2X](https://github.com/k4yt3x/video2x) (quiet), [QualityScaler](https://github.com/Djdefrag/QualityScaler) |  |
| **Runway and Kling** | Exists | [ComfyUI](https://github.com/Comfy-Org/ComfyUI) | GPL-3.0 |  | The app is open. Each video model has its own licence. |
| **Synthesia and HeyGen** | Missing: partly covered | [VoiceStudio](https://github.com/debpalash/VoiceStudio) (new) | AGPL-3.0 | [Duix Avatar](https://github.com/duixcom/Duix-Avatar) (not open source, quiet) | The best-known project limits what you may do with it. |
| **Frame.io** | Exists | [Clapshot](https://github.com/elonen/clapshot) | GPL-2.0 |  |  |
| **ShotGrid and ftrack** | Exists | [Kitsu](https://github.com/cgwire/kitsu) | AGPL-3.0 |  |  |
| **StudioBinder and Movie Magic** | New, unproven | [Open Shot Designer](https://github.com/koosoli/OpenShotDesigner) (new) | GPL-3.0 | [Story Architect](https://github.com/story-apps/starc) |  |
| **Storyboard Pro** | Missing: partly covered |  |  | [Storyboarder](https://github.com/wonderunit/storyboarder) (not open source, stopped) | Storyboarder is loved, stopped, and not open: nobody may charge for it. |
| **Dragonframe** | Exists | [Eagle Animation](https://github.com/brick-a-brack/eagle-animation) | GPL-3.0 | [Tahoma2D](https://github.com/tahoma2d/tahoma2d) |  |
| **Resolume and MadMapper** | New, unproven | [Phosphor VJ](https://github.com/gworkshopapps/phosphor) (new) | GPL-3.0 | [MapMap](https://github.com/mapmapteam/mapmap), [Splash](https://gitlab.com/splashmapper/splash) | Phosphor VJ mixes live and fits the picture to a building. It is months old. |
| **TouchDesigner** | Exists | [TiXL](https://github.com/tixl3d/tixl) | MIT | [cables](https://github.com/cables-gl/cables), [ossia score](https://github.com/ossia/score) |  |
| **grandMA and Lightkey** | Exists | [QLC+](https://github.com/mcallegari/qlcplus) | Apache-2.0 |  |  |

## Music and audio

| Paid tool | Status | Try first | Licence | Others | Note |
| --- | --- | --- | --- | --- | --- |
| **Pro Tools** | Exists | [Ardour](https://github.com/Ardour/ardour) | GPL-2.0 | [SoundCraft](https://github.com/storytold/soundcraft) (new), [Zrythm](https://github.com/zrythm/zrythm) |  |
| **Ableton Live** | New, unproven | [Nota](https://github.com/nota-daw/nota) (new) | AGPL-3.0 | [LMMS](https://github.com/LMMS/lmms), [Ardour](https://github.com/Ardour/ardour), [Bespoke Synth](https://github.com/BespokeSynth/BespokeSynth), [Zrythm](https://github.com/zrythm/zrythm) | Nota launches clips and scenes. It is a few months old. |
| **FL Studio** | Exists, falls short | [LMMS](https://github.com/LMMS/lmms) | GPL-2.0 | [LoopCraft](https://github.com/storytold/loopcraft) (new), [Zrythm](https://github.com/zrythm/zrythm) | The last finished LMMS is from 2020. Recording sound is new in the test version. ([source](https://lmms.io/news)) |
| **Adobe Audition** | Exists | [Audacity](https://github.com/audacity/audacity) | GPL-3.0 | [Ardour](https://github.com/Ardour/ardour) |  |
| **iZotope RX** | Missing: partly covered | [Audacity](https://github.com/audacity/audacity) | GPL-3.0 | [DeepFilterNet](https://github.com/Rikorose/DeepFilterNet) (quiet) | Repairing damaged recordings has no clean tool. |
| **Serum** | Exists | [Surge XT](https://github.com/surge-synthesizer/surge) | GPL-3.0 | [Vital](https://github.com/mtytel/vital) (stopped) |  |
| **Kontakt** | Missing: partly covered | [HISE](https://github.com/christophhart/HISE) | GPL-3.0 | [sfizz](https://github.com/sfztools/sfizz), [Floe](https://github.com/floe-audio/Floe) | Good samplers exist. None opens the libraries people already own. |
| **Serato and rekordbox** | Exists | [Mixxx](https://github.com/mixxxdj/mixxx) | GPL-2.0 |  |  |
| **Sibelius** | Exists | [MuseScore Studio](https://github.com/musescore/MuseScore) | GPL-3.0 |  |  |
| **Guitar Pro** | Exists | [TuxGuitar](https://github.com/helge17/tuxguitar) | LGPL-2.1 | [MuseScore Studio](https://github.com/musescore/MuseScore) |  |
| **QLab** | New, unproven | [Inkue](https://github.com/FonograF/Inkue) (new) | GPL-3.0 | [Linux Show Player](https://github.com/FrancescoCeruti/linux-show-player), [LivePlay](https://github.com/tdoukinitsas/liveplay), [Deckboy](https://github.com/Utopian-Academy/Deckboy) (new) |  |
| **ProPresenter** | Exists | [FreeShow](https://github.com/ChurchApps/FreeShow) | GPL-3.0 | [OpenLP](https://gitlab.com/openlp/openlp) |  |
| **ElevenLabs** | New, unproven | [VoiceStudio](https://github.com/debpalash/VoiceStudio) (new) | AGPL-3.0 | [Piper](https://github.com/OHF-Voice/piper1-gpl), [Chatterbox](https://github.com/resemble-ai/chatterbox) (quiet) |  |
| **Suno and Udio** | Exists | [ACE-Step](https://github.com/ACE-Music/ACE-Step-1.5) | MIT |  |  |
| **Melodyne and Auto-Tune** | New, unproven | [PitchNet](https://github.com/SessionLoops/PitchNet) (new) | AGPL-3.0 | [OpenTune](https://github.com/YuFeng926/OpenTune) (new) | PitchNet moves single notes, chords included. It is less than a year old. |
| **FabFilter and Waves** | Exists | [LSP Plugins](https://github.com/lsp-plugins/lsp-plugins) | LGPL-3.0 | [Airwindows](https://github.com/airwindows/airwindows) |  |
| **Superior Drummer** | Missing: partly covered | [DrumCraker](https://github.com/Wamphyre/DrumCraker) | MIT |  | The player works. Large, well-recorded free drum kits are what is missing. |
| **Simply Piano and Yousician** | New, unproven | [Orfeo](https://github.com/Squarebow/Orfeo) (new) | GPL-3.0 | [MuseScore Studio](https://github.com/musescore/MuseScore) |  |
| **Loopback and SoundSource** | Exists | [Background Music](https://github.com/kyleneideck/BackgroundMusic) | GPL-2.0 | [BlackHole](https://github.com/ExistentialAudio/BlackHole), [FineTune](https://github.com/ronitsingh10/FineTune) (new) |  |
| **Voicemod** | Exists | [VCClient](https://github.com/w-okada/voice-changer) | MIT | [AVoc](https://github.com/develOseven/avoc) (quiet) |  |
| **Krisp** | New, unproven | [NoNoise Mac](https://github.com/ivalsaraj/NoNoise-Mac) (new) | MIT | [Getsu](https://github.com/skttr87/getsu) (paid parts, new), [Noise suppression for voice](https://github.com/werman/noise-suppression-for-voice), [DeepFilterNet](https://github.com/Rikorose/DeepFilterNet) (quiet), [Lull](https://github.com/psanders/lull) (quiet, new), [NoiseTorch](https://github.com/noisetorch/NoiseTorch) (stopped) | NoNoise Mac is for Macs with Apple silicon, Getsu for Windows. Both are months old. Getsu installs VB-CABLE, a free driver that is closed source. |

## Developer tools

| Paid tool | Status | Try first | Licence | Others | Note |
| --- | --- | --- | --- | --- | --- |
| **GitHub Team** | Exists | [Gitea](https://github.com/go-gitea/gitea) | MIT | [Forgejo](https://codeberg.org/forgejo/forgejo), [GitLab](https://gitlab.com/gitlab-org/gitlab) (paid parts) |  |
| **GitHub Copilot** | Exists | [Cline](https://github.com/cline/cline) | Apache-2.0 | [Continue](https://github.com/continuedev/continue), [Tabby](https://github.com/TabbyML/tabby) (paid parts, stopped) | The tools are open. The model you connect may not be. |
| **Cursor** | Exists | [Zed](https://github.com/zed-industries/zed) | GPL-3.0-or-later | [Cline](https://github.com/cline/cline), [Continue](https://github.com/continuedev/continue), [VSCodium](https://github.com/VSCodium/vscodium) | The editor is open. The model you connect may not be. |
| **Terminal coding agents** | Exists | [OpenCode](https://github.com/anomalyco/opencode) | MIT | [Goose](https://github.com/aaif-goose/goose), [Aider](https://github.com/Aider-AI/aider) | The tools are open. The model you connect may not be. |
| **JetBrains IDEs** | Exists | [VSCodium](https://github.com/VSCodium/vscodium) | MIT | [IntelliJ IDEA Open Source](https://github.com/JetBrains/intellij-community), [Zed](https://github.com/zed-industries/zed) |  |
| **Sublime Text** | Exists | [Zed](https://github.com/zed-industries/zed) | GPL-3.0-or-later | [VSCodium](https://github.com/VSCodium/vscodium) |  |
| **Postman** | Exists | [Hoppscotch](https://github.com/hoppscotch/hoppscotch) | MIT | [Bruno](https://github.com/usebruno/bruno), [Insomnia](https://github.com/Kong/insomnia), [Yaak](https://github.com/mountain-loop/yaak) |  |
| **Docker Desktop** | Exists | [Podman Desktop](https://github.com/podman-desktop/podman-desktop) | Apache-2.0 | [Rancher Desktop](https://github.com/rancher-sandbox/rancher-desktop), [Colima](https://github.com/abiosoft/colima) |  |
| **TablePlus and DataGrip** | Exists | [DBeaver Community](https://github.com/dbeaver/dbeaver) | Apache-2.0 | [DbGate](https://github.com/dbgate/dbgate), [Beekeeper Studio](https://github.com/beekeeper-studio/beekeeper-studio) (paid parts) |  |
| **GitKraken and Tower** | Exists | [SourceGit](https://github.com/sourcegit-org/sourcegit) | MIT | [lazygit](https://github.com/jesseduffield/lazygit), [GitButler](https://github.com/gitbutlerapp/gitbutler) (not open source) |  |
| **TestRail** | Exists | [Kiwi TCMS](https://github.com/kiwitcms/kiwitcms) | GPL-2.0 |  |  |
| **BrowserStack** | Missing: partly covered | [Playwright](https://github.com/microsoft/playwright) | Apache-2.0 | [Selenium](https://github.com/SeleniumHQ/selenium), [DeviceFarmer STF](https://github.com/DeviceFarmer/stf), [GADS](https://github.com/shamanec/GADS) (paid parts) | Browsers are covered. Real phones need hardware. |
| **GitBook and ReadMe** | Exists | [Docusaurus](https://github.com/meta/docusaurus) | MIT | [BookStack](https://github.com/BookStackApp/BookStack) |  |
| **Retool** | Exists | [Appsmith](https://github.com/appsmithorg/appsmith) | Apache-2.0 | [Lowcoder](https://github.com/lowcoder-org/lowcoder), [ToolJet](https://github.com/ToolJet/ToolJet) (paid parts), [Budibase](https://github.com/Budibase/budibase) (paid parts) |  |
| **Apigee and Kong Enterprise** | Exists | [Apache APISIX](https://github.com/apache/apisix) | Apache-2.0 |  |  |
| **Termius and MobaXterm** | Exists | [Tabby Terminal](https://github.com/Eugeny/tabby) | MIT | [electerm](https://github.com/electerm/electerm) |  |
| **Charles and Proxyman** | Exists | [mitmproxy](https://github.com/mitmproxy/mitmproxy) | MIT |  |  |
| **Beyond Compare** | Exists | [WinMerge](https://github.com/WinMerge/winmerge) | GPL-2.0 | [Meld](https://github.com/GNOME/meld) |  |
| **Transmit** | Exists | [Cyberduck](https://github.com/iterate-ch/cyberduck) | GPL-3.0 |  |  |
| **dbdiagram and erwin** | Exists | [drawDB](https://github.com/drawdb-io/drawdb) | AGPL-3.0 | [ChartDB](https://github.com/chartdb/chartdb) |  |
| **Perforce Helix Core** | New, unproven | [Lore](https://github.com/EpicGames/lore) (new) | MIT | [Git LFS](https://github.com/git-lfs/git-lfs), [Oxen](https://github.com/Oxen-AI/Oxen) | Lore comes from Epic Games and is a few months old. |
| **CodeRabbit** | Exists | [PR-Agent](https://github.com/The-PR-Agent/pr-agent) | MIT |  | The tool is open. The model you connect may not be. |
| **LoadRunner** | Exists | [k6](https://github.com/grafana/k6) | AGPL-3.0 | [Locust](https://github.com/locustio/locust), [Apache JMeter](https://github.com/apache/jmeter) |  |
| **Percy and Applitools** | Exists | [Visual Regression Tracker](https://github.com/Visual-Regression-Tracker/Visual-Regression-Tracker) | Apache-2.0 |  |  |
| **axe DevTools Pro** | Exists | [Accessibility Insights](https://github.com/microsoft/accessibility-insights-web) | MIT | [IBM Equal Access Checker](https://github.com/IBMa/equal-access), [axe-core](https://github.com/dequelabs/axe-core), [Pa11y](https://github.com/pa11y/pa11y) | Accessibility Insights has the guided manual tests that axe charges for. |
| **Siteimprove and axe Monitor** | Exists | [Equalify](https://github.com/EqualifyEverything/equalify) | AGPL-3.0 | [Pa11y Dashboard](https://github.com/pa11y/pa11y-dashboard), [Oobee](https://github.com/GovTechSG/oobee) | This is about accessibility. Equalify needs an Amazon Web Services account. Siteimprove also checks links, spelling and search ranking. |
| **Crowdin and Lokalise** | Exists | [Weblate](https://github.com/WeblateOrg/weblate) | GPL-3.0 | [Pontoon](https://github.com/mozilla/pontoon), [Tolgee](https://github.com/tolgee/tolgee-platform) (paid parts) |  |
| **MadCap Flare and RoboHelp** | Missing: partly covered | [Docusaurus](https://github.com/meta/docusaurus) | MIT | [DITA Open Toolkit](https://github.com/dita-ot/dita-ot) | Publishing one text in many forms works. The editor a technical writer needs is missing. |

## Hosting, data and operations

| Paid tool | Status | Try first | Licence | Others | Note |
| --- | --- | --- | --- | --- | --- |
| **Vercel, Netlify and Heroku** | Exists | [Coolify](https://github.com/coollabsio/coolify) | Apache-2.0 | [Dokku](https://github.com/dokku/dokku), [Dokploy](https://github.com/Dokploy/dokploy) (paid parts) |  |
| **Firebase** | Exists | [Supabase](https://github.com/supabase/supabase) | Apache-2.0 | [PocketBase](https://github.com/pocketbase/pocketbase), [Appwrite](https://github.com/appwrite/appwrite) |  |
| **Auth0 and Clerk** | Exists | [Keycloak](https://github.com/keycloak/keycloak) | Apache-2.0 | [ZITADEL](https://github.com/zitadel/zitadel), [Logto](https://github.com/logto-io/logto), [Better Auth](https://github.com/better-auth/better-auth) |  |
| **Okta** | Exists | [Keycloak](https://github.com/keycloak/keycloak) | Apache-2.0 | [authentik](https://github.com/goauthentik/authentik) (paid parts), [ZITADEL](https://github.com/zitadel/zitadel) |  |
| **Algolia** | Exists | [Typesense](https://github.com/typesense/typesense) | GPL-3.0 | [Meilisearch](https://github.com/meilisearch/meilisearch) (paid parts), [OpenSearch](https://github.com/opensearch-project/OpenSearch) |  |
| **Datadog and New Relic** | Exists | [OpenObserve](https://github.com/openobserve/openobserve) | AGPL-3.0 | [SigNoz](https://github.com/SigNoz/signoz) (paid parts), [Grafana](https://github.com/grafana/grafana), [Netdata](https://github.com/netdata/netdata) (paid parts) |  |
| **Splunk** | Exists | [OpenSearch](https://github.com/opensearch-project/OpenSearch) | Apache-2.0 | [OpenObserve](https://github.com/openobserve/openobserve), [Wazuh](https://github.com/wazuh/wazuh), [Graylog](https://github.com/Graylog2/graylog2-server) (not open source) |  |
| **Sentry** | Exists | [GlitchTip](https://gitlab.com/glitchtip/glitchtip-backend) | MIT | [Sentry](https://github.com/getsentry/sentry) (not open source) |  |
| **PagerDuty** | Exists | [GoAlert](https://github.com/target/goalert) | Apache-2.0 |  |  |
| **LaunchDarkly** | Exists | [Unleash](https://github.com/Unleash/unleash) | AGPL-3.0 | [Flagsmith](https://github.com/Flagsmith/flagsmith), [GrowthBook](https://github.com/growthbook/growthbook) (paid parts) |  |
| **CircleCI** | Exists | [Jenkins](https://github.com/jenkinsci/jenkins) | MIT | [Woodpecker CI](https://github.com/woodpecker-ci/woodpecker) |  |
| **JFrog Artifactory** | New, unproven | [Artifact Keeper](https://github.com/artifact-keeper/artifact-keeper) (new) | MIT | [Harbor](https://github.com/goharbor/harbor), [Forgejo](https://codeberg.org/forgejo/forgejo), [Reposilite](https://github.com/dzikoysk/reposilite), [Pulp](https://github.com/pulp/pulpcore) |  |
| **SonarQube Server** | Exists | [SonarQube Community](https://github.com/SonarSource/sonarqube) | LGPL-3.0 | [Semgrep](https://github.com/semgrep/semgrep), [SonarQube Community Branch Plugin](https://github.com/mc1arke/sonarqube-community-branch-plugin) | The free edition checks one branch. The branch plugin adds the rest. |
| **Snyk** | Exists | [Trivy](https://github.com/aquasecurity/trivy) | Apache-2.0 | [Semgrep](https://github.com/semgrep/semgrep) |  |
| **HCP Terraform** | Exists | [Terrakube](https://github.com/terrakube-io/terrakube) | Apache-2.0 | [OpenTofu](https://github.com/opentofu/opentofu) |  |
| **HashiCorp Vault Enterprise** | Exists | [OpenBao](https://github.com/openbao/openbao) | MPL-2.0 | [Infisical](https://github.com/Infisical/infisical) (paid parts) |  |
| **Doppler** | Exists | [Keyshade](https://github.com/keyshade-xyz/keyshade) | MIT | [Infisical](https://github.com/Infisical/infisical) (paid parts), [OpenBao](https://github.com/openbao/openbao) |  |
| **ngrok** | Exists | [frp](https://github.com/fatedier/frp) | Apache-2.0 | [zrok](https://github.com/openziti/zrok), [Pangolin](https://github.com/fosrl/pangolin) (paid parts) |  |
| **Fivetran** | Missing: partly covered | [dlt](https://github.com/dlt-hub/dlt) | Apache-2.0 | [Airbyte](https://github.com/airbytehq/airbyte) (not open source), [Meltano](https://github.com/meltano/meltano), [Duckle](https://github.com/slothflowlabs/duckle) (new) | Moving the data works. Hundreds of maintained connectors are the hard part. |
| **Snowflake** | Exists | [ClickHouse](https://github.com/ClickHouse/ClickHouse) | Apache-2.0 | [DuckDB](https://github.com/duckdb/duckdb) |  |
| **Oracle Database and SQL Server** | Exists | [PostgreSQL](https://github.com/postgres/postgres) | PostgreSQL |  |  |
| **Redis Enterprise** | Exists | [Valkey](https://github.com/valkey-io/valkey) | BSD-3-Clause |  |  |
| **Cloudinary** | Exists | [Openinary](https://github.com/openinary/openinary) | AGPL-3.0 | [imgproxy](https://github.com/imgproxy/imgproxy), [Thumbor](https://github.com/thumbor/thumbor) |  |
| **Zapier and Make** | Missing: paid parts only | [Activepieces](https://github.com/activepieces/activepieces) (paid parts) | MIT | [n8n](https://github.com/n8n-io/n8n) (not open source), [Huginn](https://github.com/huginn/huginn), [Node-RED](https://github.com/node-red/node-red), [Sim](https://github.com/simstudioai/sim) (paid parts), [Windmill](https://github.com/windmill-labs/windmill) (paid parts), [Automatisch](https://github.com/automatisch/automatisch) (paid parts, quiet) | Node-RED is open throughout but made for technical people. Activepieces is easy, with paid parts. |
| **UiPath and Power Automate** | Exists, short of people | [OpenRPA](https://github.com/open-rpa/openrpa) (quiet) | MPL-2.0 | [Robot Framework](https://github.com/robotframework/robotframework), [OpenAdapt](https://github.com/OpenAdaptAI/OpenAdapt) | OpenRPA has slowed down. OpenAdapt records what you do and replays it. |
| **Confluent Cloud** | Exists | [Apache Kafka](https://github.com/apache/kafka) | Apache-2.0 |  |  |
| **MongoDB Atlas** | Exists | [DocumentDB](https://github.com/documentdb/documentdb) | MIT | [FerretDB](https://github.com/FerretDB/FerretDB) (quiet) |  |
| **Red Hat OpenShift** | Exists | [Rancher](https://github.com/rancher/rancher) | Apache-2.0 |  |  |
| **Control-M and Astronomer** | Exists | [Apache Airflow](https://github.com/apache/airflow) | Apache-2.0 |  |  |
| **Alteryx** | Exists | [Orange](https://github.com/biolab/orange3) | GPL-3.0 | [Apache Hop](https://github.com/apache/hop) |  |
| **Crystal Reports** | Exists | [Eclipse BIRT](https://github.com/eclipse-birt/birt) | EPL-2.0 |  |  |
| **PRTG and SolarWinds** | Exists | [Zabbix](https://github.com/zabbix/zabbix) | AGPL-3.0 | [LibreNMS](https://github.com/librenms/librenms) |  |
| **Pingdom and Cronitor** | Exists | [Uptime Kuma](https://github.com/louislam/uptime-kuma) | MIT | [Gatus](https://github.com/TwiN/gatus), [Healthchecks](https://github.com/healthchecks/healthchecks) |  |
| **Infoblox and Device42** | Exists | [NetBox](https://github.com/netbox-community/netbox) | Apache-2.0 |  |  |
| **Collibra and Alation** | Exists | [OpenMetadata](https://github.com/open-metadata/OpenMetadata) | Apache-2.0 | [DataHub](https://github.com/datahub-project/datahub) |  |
| **Hex and Deepnote** | Exists | [marimo](https://github.com/marimo-team/marimo) | Apache-2.0 |  |  |

## AI tools

| Paid tool | Status | Try first | Licence | Others | Note |
| --- | --- | --- | --- | --- | --- |
| **ChatGPT Business** | Exists | [AnythingLLM](https://github.com/Mintplex-Labs/anything-llm) | MIT | [LibreChat](https://github.com/LibreChat-AI/LibreChat), [Open WebUI](https://github.com/open-webui/open-webui) (not open source), [Jan](https://github.com/janhq/jan) | The app is open. The model you connect may not be. |
| **Perplexity Pro** | Exists | [Vane (was Perplexica)](https://github.com/ItzCrazyKns/Vane) | MIT |  |  |
| **Lovable and Bolt** | Exists | [bolt.diy](https://github.com/stackblitz-labs/bolt.diy) | MIT | [Dyad](https://github.com/dyad-sh/dyad) (paid parts) |  |
| **Otter and Fireflies** | Exists, falls short | [Meetily](https://github.com/Zackriya-Solutions/meetily) | MIT | [Anarlog (was Hyprnote)](https://github.com/fastrepl/anarlog) (paid parts), [whisper.cpp](https://github.com/ggml-org/whisper.cpp), [Scriberr](https://github.com/rishikanthc/Scriberr) | Meetily can't tell who is speaking. Anarlog, formerly Hyprnote, can, and keeps some features paid. ([source](https://github.com/Zackriya-Solutions/meetily/issues/226)) |
| **LangSmith** | Exists | [Opik](https://github.com/comet-ml/opik) | Apache-2.0 | [Langfuse](https://github.com/langfuse/langfuse) (paid parts) |  |
| **Glean** | Exists | [Fess](https://github.com/codelibs/fess) | Apache-2.0 | [Xyne](https://github.com/xynehq/xyne), [Onyx](https://github.com/onyx-dot-app/onyx) (paid parts) |  |
| **Pinecone** | Exists | [Qdrant](https://github.com/qdrant/qdrant) | Apache-2.0 | [Weaviate](https://github.com/weaviate/weaviate) |  |
| **Weights & Biases** | Exists | [MLflow](https://github.com/mlflow/mlflow) | Apache-2.0 |  |  |
| **Rev and Trint** | Exists | [Buzz](https://github.com/chidiwilliams/buzz) | MIT | [Vibe](https://github.com/thewh1teagle/vibe) |  |
| **Dragon and Wispr Flow** | Exists | [Handy](https://github.com/cjpais/Handy) | MIT |  |  |
| **Vapi and Retell** | Exists | [Dograh](https://github.com/dograh-hq/dograh) | BSD-2-Clause | [Pipecat](https://github.com/pipecat-ai/pipecat), [LiveKit Agents](https://github.com/livekit/agents) |  |
| **NotebookLM Plus** | Exists | [Open Notebook](https://github.com/lfnovo/open-notebook) | MIT | [SurfSense](https://github.com/MODSetter/SurfSense) |  |
| **Character.AI** | Exists | [SillyTavern](https://github.com/SillyTavern/SillyTavern) | AGPL-3.0 |  | The app is open. The model you connect may not be. |
| **Labelbox** | Exists | [Label Studio](https://github.com/HumanSignal/label-studio) | Apache-2.0 | [CVAT](https://github.com/cvat-ai/cvat) |  |

## Sales, finance and running a business

| Paid tool | Status | Try first | Licence | Others | Note |
| --- | --- | --- | --- | --- | --- |
| **Salesforce** | Exists | [SuiteCRM](https://github.com/SuiteCRM/SuiteCRM) | AGPL-3.0 | [EspoCRM](https://github.com/espocrm/espocrm), [Frappe CRM](https://github.com/frappe/crm), [Twenty](https://github.com/twentyhq/twenty) (paid parts) |  |
| **Pipedrive** | Exists | [Krayin CRM](https://github.com/krayin/laravel-crm) | MIT | [Frappe CRM](https://github.com/frappe/crm), [EspoCRM](https://github.com/espocrm/espocrm), [Atomic CRM](https://github.com/marmelab/atomic-crm), [Twenty](https://github.com/twentyhq/twenty) (paid parts) |  |
| **NetSuite and SAP Business One** | Exists | [Odoo Community](https://github.com/odoo/odoo) | LGPL-3.0 | [ERPNext](https://github.com/frappe/erpnext), [Dolibarr](https://github.com/Dolibarr/dolibarr) |  |
| **QuickBooks and Xero** | Missing: partly covered | [ERPNext](https://github.com/frappe/erpnext) | GPL-3.0 | [Aureus ERP](https://github.com/aureuserp/aureuserp), [GnuCash](https://github.com/Gnucash/gnucash), [Haben](https://github.com/Speicherstadt/haben) (new), [dubbl](https://github.com/dubbl-org/dubbl) (new), [Frappe Books](https://github.com/frappe/books) (stopped), [Bigcapital](https://github.com/bigcapitalhq/bigcapital) (paid parts), [Akaunting](https://github.com/akaunting/akaunting) (not open source) | The bookkeeping exists. Bank feeds and each country's tax filing do not. |
| **FreshBooks** | Exists | [InvoiceShelf](https://github.com/InvoiceShelf/InvoiceShelf) | AGPL-3.0 | [Invoice Ninja](https://github.com/invoiceninja/invoiceninja) (not open source) |  |
| **Chargebee and Stripe Billing** | Exists | [Lago](https://github.com/getlago/lago) | AGPL-3.0 | [Kill Bill](https://github.com/killbill/killbill) |  |
| **Shopify** | Exists | [Bagisto](https://github.com/bagisto/bagisto) | MIT | [Saleor](https://github.com/saleor/saleor), [WooCommerce](https://github.com/woocommerce/woocommerce), [Medusa](https://github.com/medusajs/medusa) (paid parts) |  |
| **Square and Lightspeed** | Exists, falls short | [Open Source POS](https://github.com/opensourcepos/opensourcepos) | MIT | [Odoo Community](https://github.com/odoo/odoo), [ERPNext](https://github.com/frappe/erpnext) | Open Source Point of Sale isn't connected to card machines. You type in that a card was used. ([source](https://github.com/opensourcepos/opensourcepos/issues/4456)) |
| **Toast** | New, unproven | [Openfront Restaurant](https://github.com/openshiporg/openfront-restaurant) | MIT | [FloCafe](https://github.com/FreeOpenSourcePOS/FloCafe) (new), [Open Source POS](https://github.com/opensourcepos/opensourcepos), [TastyIgniter](https://github.com/tastyigniter/TastyIgniter), [URY](https://github.com/ury-erp/ury) | Both do orders and kitchen screens. Card terminals are missing. |
| **Tableau and Power BI** | Exists | [Apache Superset](https://github.com/apache/superset) | Apache-2.0 | [Metabase](https://github.com/metabase/metabase) (paid parts), [Redash](https://github.com/getredash/redash), [Lightdash](https://github.com/lightdash/lightdash) (paid parts) |  |
| **Gusto and ADP** | Missing: partly covered | [Frappe HR](https://github.com/frappe/hrms) | GPL-3.0 | [Horilla HR](https://github.com/horilla/horilla-hr), [Payroll Engine](https://github.com/Payroll-Engine/PayrollEngine) | Payroll rules differ in every country and must be kept current. |
| **BambooHR** | Exists | [Frappe HR](https://github.com/frappe/hrms) | GPL-3.0 | [OrangeHRM](https://github.com/orangehrm/orangehrm) |  |
| **Greenhouse and Lever** | New, unproven | [OpenATS](https://github.com/chamals3n4/OpenATS) (new) | Apache-2.0 | [Frappe HR](https://github.com/frappe/hrms), [Horilla HR](https://github.com/horilla/horilla-hr), [OpenCATS](https://github.com/opencats/OpenCATS) | OpenATS covers the whole hiring flow. It is a small project under a year old. |
| **Expensify** | Missing: partly covered | [TaxHacker](https://github.com/vas3k/TaxHacker) | MIT | [ERPNext](https://github.com/frappe/erpnext), [Frappe HR](https://github.com/frappe/hrms), [Receipt Wrangler](https://github.com/Receipt-Wrangler/receipt-wrangler), [ExpenseStuff](https://github.com/JoshuaStorm1017/expensestuff) (quiet, new) | Approval and reading a receipt each exist, in two projects. Neither has a phone app. |
| **ServiceNow and Freshservice** | Exists | [GLPI](https://github.com/glpi-project/glpi) | GPL-3.0 | [iTop](https://github.com/Combodo/iTop) |  |
| **Asset Panda** | Exists | [Snipe-IT](https://github.com/grokability/snipe-it) | AGPL-3.0 |  |  |
| **DocSend** | Exists | [Coneshare](https://github.com/coneshare/coneshare) | MIT | [Papermark](https://github.com/papermark/papermark) (paid parts) | Share a document, see who read which page. |
| **Carta** | Exists, short of people |  |  | [Captable](https://github.com/captableinc/captable) (stopped) | Captable is archived. Its last change was in September 2024. |
| **Procore** | New, unproven | [OpenConstructionERP](https://github.com/datadrivenconstruction/OpenConstructionERP) (new) | AGPL-3.0 | [Openfront Construction](https://github.com/openshiporg/openfront-construction) (new), [OpenProject](https://github.com/opf/openproject) | It has drawings, defects and a site diary. It is less than a year old. |
| **AppFolio and Buildium** | New, unproven | [OpenProperty](https://github.com/clawnify/OpenProperty) (new) | MIT | [HaVeWa](https://github.com/fgilde/hausverwaltung) (new), [Condo](https://github.com/open-condo-software/condo), [MicroRealEstate](https://github.com/microrealestate/microrealestate) (not open source) | OpenProperty tracks rent, leases and repairs. HaVeWa follows German rental law. |
| **Mindbody and Fresha** | New, unproven | [Openfront Gym](https://github.com/openshiporg/openfront-gym) | MIT | [Openfront Salon](https://github.com/openshiporg/openfront-salon), [Pronto](https://github.com/SGrappelli/pronto) (new), [Studio OS](https://github.com/Booyaka101/studio-os) (new), [Easy!Appointments](https://github.com/alextselegidis/easyappointments), [Gymie](https://github.com/lubusIN/gymie), [OpenSalon](https://github.com/clawnify/OpenSalon) (new) | Several young projects aim at all of it, for gyms, studios and salons. |
| **Gong** | New, unproven | [Playcall](https://github.com/Dphenomenal101/playcall) (new) | MIT | [whisper.cpp](https://github.com/ggml-org/whisper.cpp), [Meetily](https://github.com/Zackriya-Solutions/meetily) | Playcall scores uploaded calls. It is one person's young project. |
| **Vanta and Drata** | Exists | [Comp AI](https://github.com/trycompai/comp) | AGPL-3.0 | [Probo](https://github.com/getprobo/probo), [CISO Assistant](https://github.com/intuitem/ciso-assistant-community) (paid parts) | The software exists. The audit still costs money. |
| **Spreedly** | Exists | [Hyperswitch](https://github.com/juspay/hyperswitch) | Apache-2.0 |  |  |
| **Cloudbeds and Opera** | Exists | [QloApps](https://github.com/Qloapps/QloApps) | OSL-3.0 | [Openfront Hotel](https://github.com/openshiporg/openfront-hotel) |  |
| **Sortly and Fishbowl** | Exists | [InvenTree](https://github.com/inventree/InvenTree) | MIT | [HomeBox](https://github.com/sysadminsmedia/homebox) |  |
| **ShipStation** | Missing: partly covered |  |  | [Karrio](https://github.com/karrioapi/karrio) (paid parts, stopped) | Karrio was paused by its owners in 2026. |
| **Samsara and Geotab** | Exists | [Traccar](https://github.com/traccar/traccar) | Apache-2.0 |  |  |
| **Onfleet** | Exists | [Fleetbase](https://github.com/fleetbase/fleetbase) | AGPL-3.0 |  |  |
| **Planning Center** | Exists | [ChurchCRM](https://github.com/ChurchCRM/CRM) | MIT |  |  |
| **Blackbaud and Wild Apricot** | Exists | [CiviCRM](https://github.com/civicrm/civicrm-core) | AGPL-3.0 |  |  |
| **Clio** | New, unproven | [Openfront Law Firm](https://github.com/openshiporg/openfront-law-firm) (new) | MIT | [j-lawyer.org](https://github.com/jlawyerorg/j-lawyer-org) | Openfront Law Firm is months old. j-lawyer is made for German law firms. |
| **Lattice and Culture Amp** | Missing: partly covered | [Frappe HR](https://github.com/frappe/hrms) | GPL-3.0 |  | Reviews and goals are covered. Staff surveys with results to compare are not. |
| **Bill.com and Coupa** | New, unproven | [Payvy](https://github.com/VisiOffice/Payvy) (new) | AGPL-3.0 | [Odoo Community](https://github.com/odoo/odoo), [ERPNext](https://github.com/frappe/erpnext) | Payvy reads bills, gets them approved and pays them through one American bank. It calls itself early. |
| **Anaplan and Workday Adaptive Planning** | Missing |  |  |  | Planning a budget across teams, with versions and what-if cases. Companies use spreadsheets instead. |
| **Avalara and TaxJar** | Missing: partly covered | [OpenSalesTax](https://github.com/ejosterberg/open-sales-tax) (new) | Apache-2.0 |  | OpenSalesTax works out US rates. Filing the returns, and other countries, are missing. |
| **Gainsight** | Missing |  |  |  | Watching how customers use a product, and warning before they leave. |
| **Smile.io and LoyaltyLion** | Missing: partly covered | [Stampee](https://github.com/danlim26/stampee) (new) | MIT | [RefRef](https://github.com/amicalhq/refref) (quiet) | Stamp cards and referrals exist. Points across a shop and its website do not. |
| **PartnerStack and Rewardful** | Exists | [Refferq](https://github.com/Refferq/Refferq) | MIT | [RefRef](https://github.com/amicalhq/refref) (quiet) |  |
| **Outreach and Apollo** | New, unproven | [Sellbird](https://github.com/ethanplusai/sellbird) (new) | AGPL-3.0 | [Warmbly](https://github.com/warmbly/warmbly) (new), [OpenGTM](https://github.com/debpalash/OpenGTM) (new) | Sellbird finds leads and writes to them. It is less than a year old. The contact data still comes from a provider. |
| **Clay** | New, unproven | [OpenGTM](https://github.com/debpalash/OpenGTM) (new) | AGPL-3.0 | [TexAu](https://github.com/texauhq/texau) (quiet, new) | Both are new. The company data behind them is still bought. |
| **OneTrust** | Missing: partly covered | [Probo](https://github.com/getprobo/probo) | MIT | [PIA](https://github.com/LINCnil/pia), [Klaro](https://github.com/kiprotect/klaro) (stopped), [CISO Assistant](https://github.com/intuitem/ciso-assistant-community) (paid parts) | Impact checks, policies and cookie banners exist separately. A map of all personal data, and handling people's requests for theirs, are missing. |
| **Ironclad** | New, unproven | [draftLegal](https://github.com/AniketTati/draft-legal) (new) | AGPL-3.0 | [Aakd](https://github.com/aaked-app/aakd) (new), [Documenso](https://github.com/documenso/documenso) (paid parts) |  |
| **Genesys and Five9** | Exists | [GOautodial](https://github.com/goautodial/v4.0) | AGPL | [Unpod](https://github.com/unpod-ai/unpod) (new), [Chatwoot](https://github.com/chatwoot/chatwoot) (paid parts) |  |
| **RingCentral and 3CX** | Exists | [FusionPBX](https://github.com/fusionpbx/fusionpbx) | MPL-1.1 | [MikoPBX](https://github.com/mikopbx/Core), [FreePBX](https://github.com/FreePBX/framework) | The phone system is open. The lines still come from a carrier. |
| **Akeneo and Salsify** | Exists | [UnoPim](https://github.com/unopim/unopim) | MIT | [AtroPIM](https://github.com/atrocore/atropim), [Pimcore](https://github.com/pimcore/pimcore) (not open source) |  |
| **Skedda and Robin** | Exists | [MRBS](https://github.com/meeting-room-booking-system/mrbs-code) | GPL-2.0 |  |  |
| **NAVEX and whistleblowing lines** | Exists | [GlobaLeaks](https://github.com/globaleaks/globaleaks-whistleblowing-software) | AGPL-3.0 |  |  |
| **Relativity and Logikcull** | Exists | [FreeEed](https://github.com/shmsoft/FreeEed) | Apache-2.0 | [Datashare](https://github.com/ICIJ/datashare) |  |
| **Mambu** | Exists | [Apache Fineract](https://github.com/apache/fineract) | Apache-2.0 |  |  |
| **Bloomberg Terminal** | Missing: partly covered | [OpenBB](https://github.com/openbq-org/OpenBB) | Apache-2.0 | [Fincept Terminal](https://github.com/Fincept-Corporation/FinceptTerminal) | The software exists. The live prices and the network of traders are what people pay for. |
| **TradingView** | New, unproven | [DegenView](https://github.com/degenview/degenview) (new) | GPL-3.0 | [OpenAlgo](https://github.com/marketcalls/openalgo) | DegenView runs Pine Script on your own computer. It is a few months old. |
| **RevenueCat** | New, unproven | [openpurr](https://github.com/openpurr/openpurr) (new) | Apache-2.0 | [RevenueDot](https://github.com/revenuedot/revenuedot) (paid parts, new), [Wildberry](https://github.com/ProjWildBerry/wildberry) (stopped) | Both are months old. RevenueDot keeps some features paid. |

## Clinics, trades and local businesses

| Paid tool | Status | Try first | Licence | Others | Note |
| --- | --- | --- | --- | --- | --- |
| **Dentrix and Eaglesoft** | New, unproven | [OpenDentist](https://github.com/clawnify/OpenDentist) (new) | MIT | [Openfront Dental](https://github.com/openshiporg/openfront-dental) (new), [DentalPin](https://github.com/dentalpin/dentalpin) (not open source, new) | Two projects from this year aim at all of it. DentalPin's licence limits business use. |
| **ezyVet and Cornerstone** | New, unproven | [OpenVPM](https://github.com/evangauer/openvpm) (new) | AGPL-3.0 | [Openfront Vet Clinic](https://github.com/openshiporg/openfront-vet-clinic) (new) |  |
| **PioneerRx** | New, unproven | [Openfront Pharmacy](https://github.com/openshiporg/openfront-pharmacy) (new) | MIT | [DRXStore](https://github.com/psvim/drxstore) (new) | Prescriptions and stock are covered by a young project. Electronic prescriptions and claims to insurers aren't connected. |
| **ServiceTitan and Jobber** | New, unproven | [OpenFieldService](https://github.com/clawnify/OpenFieldService) (new) | MIT | [Crewtavo](https://github.com/jviars/crewtavo) (new), [Openfront Home Services](https://github.com/openshiporg/openfront-home-services) (new), [Odoo field service modules](https://github.com/OCA/field-service), [KodLyft FSM](https://github.com/kodlyft/fsm) (new) | Three young projects aim at all of it. |
| **Tekmetric and Mitchell 1** | New, unproven | [Openfront Auto Repair](https://github.com/openshiporg/openfront-auto-repair) (new) | MIT | [Pronto](https://github.com/SGrappelli/pronto) (new), [Torqvoice](https://github.com/Torqvoice/torqvoice) (not open source, new) | Openfront Auto Repair is weeks old. Torqvoice's licence stops others from offering it as a service. |
| **OpenTable and Resy** | New, unproven | [OpenResto](https://github.com/karanshukla/openresto) (new) | MIT | [Easy!Appointments](https://github.com/alextselegidis/easyappointments), [TastyIgniter](https://github.com/tastyigniter/TastyIgniter), [KitchenAsty](https://github.com/mighty840/kitchenasty) (new) | OpenResto takes the booking. Diners still find restaurants through the big sites. |
| **Deputy and When I Work** | Exists | [Klacks](https://github.com/HeribertG/Klacks.Api) | AGPL-3.0 | [Frappe HR](https://github.com/frappe/hrms), [Shiftplanner](https://github.com/bpalme/shiftplanner) (new) |  |
| **Brightwheel and Procare** | Missing |  |  |  | Running a nursery: check-in, daily news for parents, staff numbers and billing. Only student projects turned up. |
| **TeamSnap and SportsEngine** | New, unproven | [OpenSport](https://github.com/TheRealPress1/opensport) (new) | MIT | [Admidio](https://github.com/Admidio/admidio), [Zuluru](https://github.com/Zuluru/Zuluru3), [MudClub](https://github.com/iangullo/mudclub) | OpenSport is from this year and holds one team per installation. |
| **HoneyBook and Dubsado** | New, unproven | [Clientra](https://github.com/redmonkin/core-client-hub) (new) | AGPL-3.0 | [Unsubbed Clients](https://github.com/unsubbed/clients) (quiet, new), [Documenso](https://github.com/documenso/documenso) (paid parts), [Invoice Ninja](https://github.com/invoiceninja/invoiceninja) (not open source), [Atrium](https://github.com/Vibra-Labs/Atrium) (not open source, new) | Clientra joins clients, contracts and invoices, and is less than a year old. |
| **Pixieset and Pic-Time** | Exists | [PicPeak](https://github.com/PicPeak/picpeak) | MIT |  |  |
| **Envoy** | Missing: partly covered | [Visitas](https://github.com/djsincla/visitas) (new) | Apache-2.0 |  | Visitas signs visitors in on a tablet and is made for small workshops. |
| **Submittable and Fluxx** | Exists | [Hypha](https://github.com/HyphaApp/hypha) | BSD-3-Clause | [pretalx](https://github.com/pretalx/pretalx) |  |
| **NationBuilder** | Missing: partly covered | [CiviCRM](https://github.com/civicrm/civicrm-core) | AGPL-3.0 | [activist](https://github.com/activist-org/activist) | Supporters, donations and mailings are covered. Door-to-door lists and voter files are not. |
| **Aurora Solar and PVsyst** | Missing: partly covered | [System Advisor Model](https://github.com/NatLabRockies/SAM) | BSD-3-Clause |  | Working out the yield is covered. Laying panels out on a roof and making the quote are not. |
| **PlanSwift and Xactimate** | New, unproven | [OpenTakeoff](https://github.com/Kentucky-ai/opentakeoff) (new) | AGPL-3.0 | [Bidwright](https://github.com/braedonsaunders/bidwright) (new) |  |
| **Hy-Tek Meet Manager** | Exists, short of people | [SwimClubMeet](https://github.com/Artanemus/SCM_SwimClubMeet-R) (quiet) | GPL-3.0 |  |  |
| **Diligent and BoardEffect** | Missing: partly covered | [OpenSlides](https://github.com/OpenSlides/OpenSlides) | MIT |  | Agendas, motions and votes are covered. Private board papers with notes and signatures are not. |
| **Climate FieldView** | Missing: partly covered | [farmOS](https://github.com/farmOS/farmOS) | GPL-2.0 | [AgOpenGPS](https://github.com/AgOpenGPS-Official/AgOpenGPS), [Ekylibre](https://github.com/ekylibre/ekylibre), [Tania](https://github.com/usetania/tania-core) (quiet) | Records and tractor guidance exist separately. Yield maps from the harvester are missing. |

## Health, schools and learning

| Paid tool | Status | Try first | Licence | Others | Note |
| --- | --- | --- | --- | --- | --- |
| **Blackboard** | Exists | [Moodle](https://github.com/moodle/moodle) | GPL-3.0 | [Canvas LMS](https://github.com/instructure/canvas-lms) |  |
| **Teachable and Kajabi** | Exists | [Frappe Learning](https://github.com/frappe/lms) | AGPL-3.0 | [CourseLit](https://github.com/codelitdev/courselit), [Moodle](https://github.com/moodle/moodle) |  |
| **Clinic records (Athenahealth, SimplePractice)** | Exists | [OpenEMR](https://github.com/openemr/openemr) | GPL-3.0 | [OpenMRS](https://github.com/openmrs/openmrs-core) |  |
| **Duolingo Max** | New, unproven | [FreeLingo](https://github.com/artcc/freelingo) (new) | AGPL-3.0 | [Anki](https://github.com/ankitects/anki), [LinguaCafe](https://github.com/simjanos-dev/LinguaCafe), [LibreLingo](https://github.com/kantord/LibreLingo) (stopped) | FreeLingo writes its lessons with AI. Nobody has checked how well they teach. |
| **Kahoot!** | Exists | [ClassQuiz](https://github.com/mawoka-myblock/ClassQuiz) | MPL-2.0 |  |  |
| **PowerSchool** | Exists | [Gibbon](https://github.com/GibbonEdu/core) | GPL-3.0 |  |  |
| **Ex Libris Alma** | Exists | [Koha](https://github.com/Koha-Community/Koha) | GPL-3.0 |  |  |
| **Articulate 360** | New, unproven | [CourseCraft](https://github.com/ad1-kamath/coursecraft) (new) | Apache-2.0 | [Lumi](https://github.com/Lumieducation/Lumi), [eXeLearning](https://github.com/exelearning/exelearning), [Xerte Online Toolkits](https://github.com/thexerteproject/xerteonlinetoolkits), [Adapt Authoring](https://github.com/adaptlearning/adapt_authoring) (quiet) | CourseCraft has slides, layers and triggers, and calls itself early. |
| **Turnitin** | Missing: partly covered | [Noplag Engine](https://github.com/NoplagLabs/noplag-engine) (quiet, new) | Apache-2.0 |  | Comparing papers you already have works. Turnitin's strength is its archive of everyone else's. |
| **Gradescope** | Missing: partly covered | [Submitty](https://github.com/Submitty/Submitty) | BSD-3-Clause |  | Marking code and exams is covered. Grouping the same answers to mark them once is not. |
| **ClassDojo and Seesaw** | Missing |  |  |  | Children's work, praise and messages to parents, made for young classes. |
| **Nearpod and Edpuzzle** | Missing: partly covered | [Claper](https://github.com/ClaperCo/Claper) | AGPL-3.0 | [Lumi](https://github.com/Lumieducation/Lumi) | Lumi puts questions into videos and slides. Running the lesson live, and seeing who is stuck, is missing. |
| **LanSchool and NetSupport School** | Exists | [Veyon](https://github.com/veyon/veyon) | GPL-2.0 |  |  |
| **Respondus LockDown Browser** | Exists | [Safe Exam Browser](https://github.com/SafeExamBrowser/seb-win-refactoring) | MPL-2.0 |  |  |
| **SMART Notebook** | Exists | [OpenBoard](https://github.com/OpenBoard-org/OpenBoard) | GPL-3.0 |  |  |
| **Proloquo2Go** | Exists | [Cboard](https://github.com/cboard-org/cboard) | GPL-3.0 |  |  |

## Science, statistics and maps

| Paid tool | Status | Try first | Licence | Others | Note |
| --- | --- | --- | --- | --- | --- |
| **MATLAB and Simulink** | Missing: partly covered | [GNU Octave](https://github.com/gnu-octave/octave) | GPL-3.0 | [Scilab](https://gitlab.com/scilab/scilab) | Octave runs much MATLAB code. Simulink and the toolboxes are the gap. |
| **Mathematica** | Exists | [SageMath](https://github.com/sagemath/sage) | GPL-3.0 |  |  |
| **SPSS** | Exists | [JASP](https://github.com/jasp-stats/jasp-desktop) | AGPL-3.0 | [jamovi](https://github.com/jamovi/jamovi), [R](https://github.com/wch/r-source) |  |
| **SAS and Stata** | Exists | [R](https://github.com/wch/r-source) | GPL-2.0 |  |  |
| **GraphPad Prism and OriginPro** | New, unproven | [SigCurve](https://github.com/jameshyojaelee/SigCurve) (new) | MIT | [Helix](https://github.com/mickaphd/Helix) (new), [jamovi](https://github.com/jamovi/jamovi), [LabPlot](https://github.com/KDE/labplot) | Two projects from this year aim at Prism. Check their numbers before you publish. |
| **ChemDraw** | Exists | [Ketcher](https://github.com/epam/ketcher) | Apache-2.0 |  |  |
| **SnapGene** | New, unproven | [pStash](https://github.com/jameshyojaelee/pStash) (new) | MIT | [GATC](https://github.com/ArchitektSpeer/GATC) (new), [UGENE](https://github.com/ugeneunipro/ugene), [OpenCloning](https://github.com/OpenCloning/OpenCloning) | Two plasmid editors from this year aim at all of it. |
| **Benchling** | Missing: partly covered | [eLabFTW](https://github.com/elabftw/elabftw) | AGPL-3.0 | [SciNote](https://github.com/scinote-eln/scinote-web), [Chemotion ELN](https://github.com/ComPlat/chemotion_ELN), [pStash](https://github.com/jameshyojaelee/pStash) (new) | Notebooks are covered. Sequence design inside them is not. |
| **NVivo and MAXQDA** | Exists | [QualCoder](https://github.com/ccbogel/QualCoder) | LGPL-3.0 | [Taguette](https://github.com/remram44/taguette) (quiet) |  |
| **ArcGIS Pro** | Exists | [QGIS](https://github.com/qgis/QGIS) | GPL-2.0 |  |  |
| **Google Maps Platform and Mapbox** | Missing: partly covered | [MapLibre](https://github.com/maplibre/maplibre-gl-js) | MIT | [Valhalla](https://github.com/valhalla/valhalla), [Nominatim](https://github.com/osm-search/Nominatim), [Protomaps](https://github.com/protomaps/PMTiles) | Maps, routes and search exist separately. Traffic and place data do not. |
| **LabWare** | Exists | [SENAITE](https://github.com/senaite/senaite.core) | GPL-2.0 |  |  |
| **OsiriX MD** | Exists | [OHIF Viewer](https://github.com/OHIF/Viewers) | MIT | [3D Slicer](https://github.com/Slicer/Slicer), [Weasis](https://github.com/nroduit/Weasis) |  |
| **PixInsight** | Exists | [Siril](https://gitlab.com/free-astro/siril) | GPL-3.0 |  |  |
| **Covidence** | Missing: partly covered | [ASReview](https://github.com/asreview/asreview) | Apache-2.0 |  | Choosing which papers to read is covered. Two people taking data out and settling differences is not. |
| **Medidata Rave** | Exists | [LibreClinica](https://github.com/reliatec-gmbh/LibreClinica) | LGPL-3.0 |  |  |

## Files, backup and virtual machines

| Paid tool | Status | Try first | Licence | Others | Note |
| --- | --- | --- | --- | --- | --- |
| **Dropbox, Box and OneDrive** | Exists | [Nextcloud](https://github.com/nextcloud/server) | AGPL-3.0 | [OpenCloud](https://github.com/opencloud-eu/opencloud), [Seafile](https://github.com/haiwen/seafile-server), [Syncthing](https://github.com/syncthing/syncthing) |  |
| **Backblaze and Carbonite** | Exists | [restic](https://github.com/restic/restic) | BSD-2-Clause | [Kopia](https://github.com/kopia/kopia), [Duplicati](https://github.com/duplicati/duplicati) (paid parts) | The backup software is open. You still need somewhere to store the copy. |
| **Acronis** | Exists | [UrBackup](https://github.com/uroni/urbackup_backend) | AGPL-3.0 |  |  |
| **Veeam** | Exists | [Bareos](https://github.com/bareos/bareos) | AGPL-3.0 | [Proxmox VE](https://github.com/proxmox/pve-manager) |  |
| **VMware vSphere** | Exists | [XCP-ng](https://github.com/xcp-ng/xcp) | GPL-2.0 | [Proxmox VE](https://github.com/proxmox/pve-manager), [Incus](https://github.com/lxc/incus) |  |
| **Parallels Desktop** | New, unproven | [BoxCraft](https://github.com/storytold/boxcraft) (new) | Apache-2.0 | [UTM](https://github.com/utmapp/UTM) | Fast 3D graphics in Windows is the gap. |
| **Unraid** | Exists | [openmediavault](https://github.com/openmediavault/openmediavault) | GPL-3.0 | [TrueNAS](https://github.com/truenas/middleware) |  |
| **WinRAR** | Exists | [PeaZip](https://github.com/peazip/PeaZip) | LGPL-3.0 | [7-Zip](https://github.com/ip7z/7zip) (quiet) |  |

## Security and remote access

| Paid tool | Status | Try first | Licence | Others | Note |
| --- | --- | --- | --- | --- | --- |
| **1Password and LastPass** | Exists | [Vaultwarden](https://github.com/dani-garcia/vaultwarden) | AGPL-3.0 | [KeePassXC](https://github.com/keepassxreboot/keepassxc), [Passbolt](https://github.com/passbolt/passbolt_api), [Bitwarden](https://github.com/bitwarden/clients) (paid parts) |  |
| **TeamViewer and AnyDesk** | Exists | [RustDesk](https://github.com/rustdesk/rustdesk) | AGPL-3.0 | [MeshCentral](https://github.com/Ylianst/MeshCentral) |  |
| **Citrix** | Missing: partly covered | [KasmVNC](https://github.com/kasmtech/KasmVNC) | GPL-2.0 | [Apache Guacamole](https://github.com/apache/guacamole-client) | Reaching one machine from a browser works. Publishing Windows apps to many people does not. |
| **Jamf and Intune** | Missing: paid parts only | [Fleet](https://github.com/fleetdm/fleet) (paid parts) | MIT | [MicroMDM](https://github.com/micromdm/micromdm) (quiet) | Fleet manages Macs, Windows and phones. Several features need a paid licence. |
| **NinjaOne** | Missing: paid parts only | [Breeze](https://github.com/LanternOps/breeze) (paid parts, new) | AGPL-3.0 | [Tactical RMM](https://github.com/amidaware/tacticalrmm) (not open source), [MeshCentral](https://github.com/Ylianst/MeshCentral) | Breeze is close, but parts of it need a paid licence. Tactical RMM isn't under an open source one. |
| **Tailscale** | Exists | [Headscale](https://github.com/juanfont/headscale) | BSD-3-Clause | [NetBird](https://github.com/netbirdio/netbird) |  |
| **Zscaler and Cloudflare Access** | Missing: partly covered | [NetBird](https://github.com/netbirdio/netbird) | AGPL-3.0 | [Pomerium](https://github.com/pomerium/pomerium), [OpenZiti](https://github.com/openziti/ziti) | Private access to your own apps is covered. Filtering all web traffic is not. |
| **Norton and Malwarebytes** | Missing: partly covered | [ClamAV](https://github.com/Cisco-Talos/clamav) | GPL-2.0 |  | Finding known viruses works. Keeping up with new ones takes a lab. |
| **CrowdStrike Falcon** | Missing: partly covered | [Wazuh](https://github.com/wazuh/wazuh) | GPL-2.0 and AGPL-3.0 | [Velociraptor](https://github.com/Velocidex/velociraptor) | Wazuh watches and reports. Stopping an attack on its own is behind. |
| **Nessus** | Exists | [OpenVAS](https://github.com/greenbone/openvas-scanner) | GPL-2.0 |  |  |
| **Burp Suite Professional** | Exists | [ZAP](https://github.com/zaproxy/zaproxy) | Apache-2.0 |  |  |
| **Little Snitch** | Exists | [OpenSnitch](https://github.com/evilsocket/opensnitch) | GPL-3.0 | [LuLu](https://github.com/objective-see/LuLu) |  |
| **IDA Pro** | Exists | [Ghidra](https://github.com/NationalSecurityAgency/ghidra) | Apache-2.0 |  |  |
| **Fortinet and Sophos firewalls** | Exists | [OPNsense](https://github.com/opnsense/core) | BSD-2-Clause |  |  |
| **Teleport and StrongDM** | Exists | [Warpgate](https://github.com/warp-tech/warpgate) | Apache-2.0 |  |  |
| **KnowBe4** | Exists, short of people |  |  | [Gophish](https://github.com/gophish/gophish) (stopped) | Sending the test emails works. Training courses are missing. |
| **NextDNS** | Exists | [Pi-hole](https://github.com/pi-hole/pi-hole) | EUPL-1.2 | [AdGuard Home](https://github.com/AdguardTeam/AdGuardHome) |  |
| **Parsec** | Exists | [Sunshine](https://github.com/SunshineStream/Sunshine) | GPL-3.0 |  |  |
| **Proofpoint and Mimecast** | Exists | [Proxmox Mail Gateway](https://github.com/proxmox/pmg-api) | AGPL-3.0 | [Rspamd](https://github.com/rspamd/rspamd) | Spam, viruses and quarantine are covered. Links aren't checked again when someone clicks. |
| **CyberArk** | Exists | [JumpServer](https://github.com/jumpserver/jumpserver) | GPL-3.0 |  |  |
| **Microsoft Purview and Symantec DLP** | New, unproven | [BSC DLP Community](https://github.com/marianabsctba/BSC_DLP_Community) (new) | AGPL-3.0 | [Manara](https://github.com/PritrakSecurity/manara) (new) | BSC DLP watches Windows and Linux computers, and is from this year. Manara keeps some features paid. |
| **Tines and Splunk SOAR** | Exists | [Shuffle](https://github.com/Shuffle/Shuffle) | AGPL-3.0 |  |  |
| **EnCase and FTK** | Exists | [Autopsy](https://github.com/sleuthkit/autopsy) | Apache-2.0 |  |  |
| **Cellebrite** | Missing: partly covered | [Mobile Verification Toolkit](https://github.com/mvt-project/mvt) | MPL-2.0 | [ALEAPP](https://github.com/abrignoni/ALEAPP) | Reading a copy of a phone works. Making the copy from a locked phone doesn't. |
| **Qustodio and Bark** | Missing: partly covered | [ScreenGuard](https://github.com/adambie/screenguard) (new) | AGPL-3.0 | [Child Screen Time](https://github.com/childscreentime/cst) (stopped) | ScreenGuard is for Linux. Children mostly use phones, and the Android project has stopped. |
| **Truecaller and RoboKiller** | Missing: partly covered | [SpamBlocker](https://github.com/aj3423/SpamBlocker) | MIT | [CallGuard](https://github.com/al-shukran/callguard) (new), [SpamSniper](https://github.com/ffimnsr/spam-sniper) (new) | SpamBlocker is for Android and SpamSniper for the iPhone. Naming an unknown caller works only in India, with CallGuard. |
| **Incogni and DeleteMe** | New, unproven | [auto-identity-remove](https://github.com/stephenlthorn/auto-identity-remove) (new) | MIT | [OpenOptOut](https://github.com/rlnunez/OpenOptOut) (new) | It asks data brokers in the United States to remove you. It is less than a year old. |
| **MailStore** | Exists | [Open Archiver](https://github.com/LogicLabs-OU/OpenArchiver) | AGPL-3.0 | [Mail-Archiver](https://github.com/s1t5/mail-archiver) |  |

## Desktop utilities

| Paid tool | Status | Try first | Licence | Others | Note |
| --- | --- | --- | --- | --- | --- |
| **Raycast Pro and Alfred** | Exists | [Flow Launcher](https://github.com/Flow-Launcher/Flow.Launcher) | MIT | [Vicinae](https://github.com/vicinaehq/vicinae), [Ueli](https://github.com/oliverschwendener/ueli) (stopped) | Good on Windows and Linux. The Mac is behind. |
| **Magnet** | Exists | [Rectangle](https://github.com/rxhanson/Rectangle) | MIT |  |  |
| **TextExpander** | Exists | [Espanso](https://github.com/espanso/espanso) | GPL-3.0 |  |  |
| **Paste** | Exists | [Maccy](https://github.com/p0deje/Maccy) | MIT | [CopyQ](https://github.com/hluk/CopyQ) |  |
| **Bartender** | New, unproven | [Thaw](https://github.com/thaw-app/Thaw) (new) | GPL-3.0 | [Ice](https://github.com/jordanbaird/Ice) (stopped) |  |
| **iStat Menus** | Exists | [Stats](https://github.com/exelban/stats) | MIT |  |  |
| **CleanMyMac** | New, unproven | [PureMac](https://github.com/momenbasel/PureMac) (new) | MIT | [Kudu](https://github.com/AdventDevInc/kudu) (new), [MacSai](https://github.com/iliyami/MacSai) (new), [Burrow](https://github.com/caezium/burrow) (new), [Mole](https://github.com/tw93/Mole), [BleachBit](https://github.com/bleachbit/bleachbit) |  |
| **Internet Download Manager** | Exists | [AB Download Manager](https://github.com/amir1376/ab-download-manager) | Apache-2.0 | [Mister Download Manager](https://github.com/anefzaoui/misterdownloadmanager) (new) |  |
| **Keyboard Maestro and BetterTouchTool** | Exists, falls short | [AutoHotkey](https://github.com/AutoHotkey/AutoHotkey) | GPL-2.0 | [Hammerspoon](https://github.com/Hammerspoon/hammerspoon) (quiet) | Both need you to write a script. Building a macro by clicking is missing. ([source](https://www.hammerspoon.org/)) |
| **Wallpaper Engine** | Exists | [Lively Wallpaper](https://github.com/lively-community/lively) | GPL-3.0 |  |  |
| **Start11** | Exists | [Open-Shell](https://github.com/Open-Shell/Open-Shell-Menu) | MIT |  |  |
| **Freedom and Cold Turkey** | Exists | [SelfControl](https://github.com/SelfControlApp/selfcontrol) | GPL-3.0 |  |  |
| **RescueTime** | Exists | [ActivityWatch](https://github.com/ActivityWatch/activitywatch) | MPL-2.0 |  |  |
| **Paragon NTFS** | New, unproven | [NTFSTool](https://github.com/ntfstool/ntfstool) (paid parts) | MIT | [ntfs-macos](https://github.com/kurok/ntfs-macos) (new) | NTFSTool is free, but the part that writes to the disk comes without its source code. ntfs-macos is open but still a preview, and its page says not to use it on drives that matter. |
| **Revo Uninstaller** | Exists | [Bulk Crap Uninstaller](https://github.com/BCUninstaller/Bulk-Crap-Uninstaller) | Apache-2.0 |  | It works well, and its page says it is looking for maintainers. ([source](https://github.com/BCUninstaller/Bulk-Crap-Uninstaller)) |
| **Synergy** | Exists | [Deskflow](https://github.com/deskflow/deskflow) | GPL-2.0 |  |  |
| **Total Commander and Directory Opus** | Exists | [Double Commander](https://github.com/doublecmd/doublecmd) | GPL-2.0 | [muCommander](https://github.com/mucommander/mucommander) |  |
| **Disk Drill and EaseUS Data Recovery** | New, unproven | [RecovMe](https://github.com/trevnedai/recovme) (new) | GPL-3.0 | [Open Recovr](https://github.com/jlerouge/open-recovr) (new), [TestDisk and PhotoRec](https://github.com/cgsecurity/testdisk) | Both show what they found and let you save it. They are months old. |
| **CamScanner and Adobe Scan** | Exists | [OSS Document Scanner](https://github.com/ossappscollective/OSS-DocumentScanner) | MIT |  |  |
| **ABBYY FineReader** | Exists | [gImageReader](https://github.com/manisandro/gImageReader) | GPL-3.0 | [OCRmyPDF](https://github.com/ocrmypdf/OCRmyPDF), [NAPS2](https://github.com/cyanfish/naps2), [Umi-OCR](https://github.com/hiroi-sora/Umi-OCR) (stopped) |  |
| **JAWS** | Exists | [NVDA](https://github.com/nvaccess/nvda) | GPL-2.0 |  |  |
| **Speechify** | Exists | [OpenReader](https://github.com/richardr1126/openreader) | MIT | [Readest](https://github.com/readest/readest) |  |

## Apps that come with your hardware

| Paid tool | Status | Try first | Licence | Others | Note |
| --- | --- | --- | --- | --- | --- |
| **Logitech Options+** | New, unproven | [Mouser](https://github.com/TomBadash/Mouser) (new) | MIT | [Solaar](https://github.com/pwr-Solaar/Solaar), [LinearMouse](https://github.com/linearmouse/linearmouse), [Piper](https://github.com/libratbag/piper) (quiet) | Mouser remaps the MX mice and is less than a year old. Solaar covers more devices and is for Linux. |
| **Razer Synapse and Corsair iCUE** | New, unproven | [Secretarybird](https://github.com/infinityInfinite/secbird) (new) | Apache-2.0 | [UnSynapsed](https://github.com/remesis/UnSynapsed) (new), [OpenRGB](https://github.com/CalcProgrammer1/OpenRGB), [OpenRazer](https://github.com/openrazer/openrazer), [ckb-next](https://github.com/ckb-next/ckb-next), [NagaController](https://github.com/DParent10/NagaController), [Piper](https://github.com/libratbag/piper) (quiet) | Two new projects set buttons, macros and lights on Razer devices. For Corsair, buttons and macros work on Linux only. |
| **Elgato Stream Deck app** | Exists | [OpenDeck](https://github.com/nekename/OpenDeck) | GPL-3.0 | [Bitfocus Companion](https://github.com/bitfocus/companion) |  |
| **HP Smart and other printer apps** | New, unproven | [Inkvolt](https://github.com/gabandres/inkvolt) (new) | AGPL-3.0 | [NAPS2](https://github.com/cyanfish/naps2), [PAPPL](https://github.com/michaelrsweet/pappl) | Inkvolt shows ink, scans and copies with any brand, on Windows. It is months old. |
| **VueScan and SilverFast** | Missing: partly covered | [NAPS2](https://github.com/cyanfish/naps2) | GPL-2.0 | [MacScannerX](https://github.com/HassanNiazi/MacScannerX) (new) | Paper is covered. Film, slides and most scanners without a driver are not. |
| **iMazing** | New, unproven | [Phosphor](https://github.com/momenbasel/Phosphor) (new) | MIT | [libimobiledevice](https://github.com/libimobiledevice/libimobiledevice), [iBackep](https://github.com/redromnon/iBackep) (quiet) | Phosphor is for the Mac and is less than a year old. |
| **Duet Display and Luna Display** | New, unproven | [OpenDisplay](https://github.com/peetzweg/opendisplay) (new) | GPL-3.0 |  |  |
| **AirServer and Reflector** | Exists | [UxPlay](https://github.com/FDH2/UxPlay) | GPL-3.0 |  |  |
| **BetterDisplay** | Exists | [MonitorControl](https://github.com/MonitorControl/MonitorControl) | MIT | [Crisp](https://github.com/didriksg/Crisp) (new) |  |
| **Fitbit, Whoop and Garmin apps** | Missing: partly covered | [Gadgetbridge](https://codeberg.org/Freeyourgadget/Gadgetbridge) | AGPL-3.0 |  | Gadgetbridge needs no account and supports many watches. It is for Android only. |
| **OBDeleven and VCDS** | New, unproven | [Caruspex](https://github.com/SenseiIssei/Caruspex) (new) | MIT | [OpenVehicleDiag](https://github.com/rnd-ash/OpenVehicleDiag) (stopped) | Caruspex says it covers every brand. It is a few months old. |

## Home, media and personal life

| Paid tool | Status | Try first | Licence | Others | Note |
| --- | --- | --- | --- | --- | --- |
| **Google Photos and iCloud Photos** | Exists | [Immich](https://github.com/immich-app/immich) | AGPL-3.0 | [PhotoPrism](https://github.com/photoprism/photoprism), [Ente](https://github.com/ente/ente) |  |
| **Plex Pass** | Exists | [Jellyfin](https://github.com/jellyfin/jellyfin) | GPL-2.0 |  |  |
| **Roon** | Exists | [Music Assistant](https://github.com/music-assistant/server) | Apache-2.0 | [Lyrion Music Server](https://github.com/LMS-Community/slimserver), [Navidrome](https://github.com/navidrome/navidrome) | Playing in every room works. Roon's notes and credits for each album are missing. |
| **Ring and Nest Aware** | Exists | [Frigate](https://github.com/blakeblackshear/frigate) | MIT | [ZoneMinder](https://github.com/ZoneMinder/zoneminder) |  |
| **Control4** | Exists | [Home Assistant](https://github.com/home-assistant/core) | Apache-2.0 |  |  |
| **YNAB** | Exists | [Actual Budget](https://github.com/actualbudget/actual) | MIT | [Firefly III](https://github.com/firefly-iii/firefly-iii) |  |
| **Monarch Money** | Exists | [Sure](https://github.com/we-promise/sure) | AGPL-3.0 | [Firefly III](https://github.com/firefly-iii/firefly-iii), [Ghostfolio](https://github.com/ghostfolio/ghostfolio) |  |
| **Splitwise Pro** | Exists | [Spliit](https://github.com/spliit-app/spliit) | MIT |  |  |
| **TurboTax** | Missing: partly covered | [Direct File](https://github.com/IRS-Public/direct-file) (quiet) | CC0-1.0 |  | Every country is its own product, updated every year. |
| **Strava** | Missing: partly covered | [Endurain](https://github.com/endurain-project/endurain) | AGPL-3.0 | [FitTrackee](https://github.com/SamR1/FitTrackee), [OpenAthlete](https://github.com/openathleteorg/openathlete), [Tempo](https://github.com/trevordavies095/tempo) | Endurain and FitTrackee keep and share your activities. You record them with another app. |
| **MyFitnessPal Premium** | Exists | [OpenNutriTracker](https://github.com/simonoppowa/OpenNutriTracker) | GPL-3.0 | [wger](https://github.com/wger-project/wger) |  |
| **Family Tree Maker** | Exists | [Gramps](https://github.com/gramps-project/gramps) | GPL-2.0 |  |  |
| **Readwise Reader** | Missing: partly covered | [Karakeep](https://github.com/karakeep-app/karakeep) | AGPL-3.0 | [Linkwarden](https://github.com/linkwarden/linkwarden), [wallabag](https://github.com/wallabag/wallabag), [Readeck](https://codeberg.org/readeck/readeck) | Highlights, spaced review and one inbox for everything you read. |
| **Instapaper Premium** | Exists | [Karakeep](https://github.com/karakeep-app/karakeep) | AGPL-3.0 | [wallabag](https://github.com/wallabag/wallabag) |  |
| **Feedly Pro** | Exists | [FreshRSS](https://github.com/FreshRSS/FreshRSS) | AGPL-3.0 | [Miniflux](https://github.com/miniflux/v2) |  |
| **Paprika** | Exists | [Mealie](https://github.com/mealie-recipes/mealie) | AGPL-3.0 | [Tandoor Recipes](https://github.com/TandoorRecipes/recipes) (not open source) |  |
| **TripIt Pro** | New, unproven | [TREK](https://github.com/liketrek/TREK) (new) | AGPL-3.0 | [AdventureLog](https://github.com/seanmorley15/AdventureLog), [TRIP](https://github.com/itskovacs/trip) |  |
| **Rocket Money** | Exists | [Wallos](https://github.com/ellite/Wallos) | GPL-3.0 | [Sure](https://github.com/we-promise/sure) |  |
| **Calm and Headspace** | Exists | [Medito](https://github.com/meditohq/medito-app) | AGPL-3.0 |  |  |
| **TrainingPeaks** | Exists | [GoldenCheetah](https://github.com/GoldenCheetah/GoldenCheetah) | GPL-3.0 | [OpenAthlete](https://github.com/openathleteorg/openathlete) |  |
| **Strong and Hevy** | Exists | [LiftLog](https://github.com/LiamMorrow/LiftLog) | AGPL-3.0 | [wger](https://github.com/wger-project/wger) |  |
| **AllTrails and Gaia GPS** | Exists | [Organic Maps](https://github.com/organicmaps/organicmaps) | Apache-2.0 | [OsmAnd](https://github.com/osmandapp/OsmAnd) (paid parts) |  |
| **Flo Premium** | Exists | [drip](https://gitlab.com/bloodyhealth/drip) | GPL-3.0 |  |  |
| **Life360** | New, unproven | [Paralino](https://github.com/paralino/paralino) (new) | AGPL-3.0 | [Dawarich](https://github.com/Freika/dawarich) |  |
| **ForeFlight** | Missing: partly covered | [Enroute](https://github.com/Akaflieg-Freiburg/enroute) | GPL-3.0 | [OpenEFB](https://github.com/sternryan/openefb) (new), [AvareX](https://github.com/apps4av/avarex) (not open source), [Blueside](https://github.com/l984-451/blueside) (not open source, quiet, new) | Enroute is open and flies in good weather. Flying by instruments needs AvareX or Blueside, and neither is under an open licence. |
| **Navionics** | Exists | [OpenCPN](https://github.com/OpenCPN/OpenCPN) | GPL-2.0 |  | The plotter is open. Charts come from each country, and some are sold. |
| **Zwift and TrainerRoad** | New, unproven | [REZVIVO](https://github.com/thpg/rezvivo) (new) | GPL-3.0 | [VeloForge](https://github.com/hmaltawil/veloforge-1) (new), [WattRoom](https://github.com/natrontech/wattroom) (new), [Penguin Pass](https://github.com/shotah/penguin_pass) (new), [GoldenCheetah](https://github.com/GoldenCheetah/GoldenCheetah), [Auuki](https://github.com/dvmarinoff/Auuki) | Four projects from this year ride in 3D. WattRoom lets friends ride together. |
| **Hudl and Dartfish** | Missing: partly covered | [Kinovea](https://github.com/Kinovea/Kinovea) | GPL-2.0 | [Tracker](https://github.com/OpenSourcePhysics/tracker), [Basketball Video Analyzer](https://github.com/kauredo/basketball-video-analyzer) | Tagging a whole match works for basketball. Other sports, and watching together online, are missing. |
| **ChessBase** | Exists | [En Croissant](https://github.com/franciscoBSalgueiro/en-croissant) | GPL-3.0 |  |  |
| **Ham Radio Deluxe** | Exists | [CQRLOG](https://github.com/ok2cqr/cqrlog) | GPL-2.0 |  |  |
| **PictureThis and Planta** | New, unproven | [OpenPlants](https://github.com/domai-tb/OpenPlants) (new) | AGPL-3.0 |  | OpenPlants names plants on the phone itself. It is a few months old. |

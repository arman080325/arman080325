<!--
  FIELD ATLAS · Edition 08 of the profile README.
  Every plate is a static, self-contained SVG in assets/profile-readme-08/, drawn by
  scripts/build_field_atlas.py from a dated survey of public repositories
  (assets/profile-readme-08/source/survey.json). Light and dark plates switch with the
  viewer's GitHub theme through <picture>.
-->

<a name="cover"></a>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/profile-readme-08/cover-dark.svg">
  <img src="assets/profile-readme-08/cover-light.svg" width="100%" alt="Field Atlas of Arman Ahemad Khan, Edition 08. A full-stack developer and computer science student, surveying the ground between building software and securing it. Bhubaneswar, India. On the right, an expedition identification seal, archive AK-001, holding an ASCII rendering of the GitHub avatar.">
</picture>

<p align="center">
  <a href="https://www.arman-portfolio.online/"><b>arman-portfolio.online</b></a>
  &nbsp;·&nbsp;
  <a href="https://github.com/arman080325">GitHub</a>
  &nbsp;·&nbsp;
  <a href="https://www.linkedin.com/in/arman-ahemad-khan">LinkedIn</a>
</p>

<p align="center">
  <sub>
    <a href="#orientation">II&nbsp;Orientation</a> ·
    <a href="#topography">III&nbsp;Topography</a> ·
    <a href="#expeditions">IV&nbsp;Expeditions</a> ·
    <a href="#constellation">V&nbsp;Constellation</a> ·
    <a href="#frontier">VI&nbsp;Frontier</a> ·
    <a href="#chronology">VII&nbsp;Chronology</a> ·
    <a href="#workshop">VIII&nbsp;Workshop</a> ·
    <a href="#return">IX&nbsp;Return&nbsp;to&nbsp;base</a>
  </sub>
</p>

<br>

<a name="orientation"></a>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/profile-readme-08/plate-orientation-dark.svg">
  <img src="assets/profile-readme-08/plate-orientation-light.svg" width="100%" alt="Plate II: Orientation, in the explorer's own words.">
</picture>

I'm **Arman Ahemad Khan**, a B.Tech CSE student ('23–'27) at Silicon Institute of Technology, Bhubaneswar, and a **Cybersecurity Intern** working on penetration testing and web application security.

Most of my work happens on the border between two territories. I build full-stack products, and then I walk back over them the way an attacker would. DevVault fetches pages that users paste in, so its capture step validates every URL against private and internal addresses before it makes a request. SiteShield exists to read untrusted websites, so it treats everything it fetches as hostile input. TripBoss started as a static travel site that shipped its API keys to every browser; the rebuild moved those keys onto the server.

This atlas is a map of that ground. Every expedition on it is a public repository on this account, surveyed on **2 December 2026**.

<br>

<a name="topography"></a>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/profile-readme-08/plate-topography-dark.svg">
  <img src="assets/profile-readme-08/plate-topography-light.svg" width="100%" alt="Plate III: Technology topography, charted from public repositories and the stated toolkit.">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/profile-readme-08/topography-dark.svg">
  <img src="assets/profile-readme-08/topography-light.svg" width="100%" alt="A map of six technology regions joined by trade routes. Languages: Java, TypeScript, JavaScript, Python, SQL, HTML and CSS. Frontend: React, Next.js, Vite, Tailwind CSS. Backend: Spring Boot, Node.js, Express, NestJS, FastAPI, Celery. Data: PostgreSQL, MongoDB, Redis, Prisma, Supabase, Turso. Delivery and testing: Vercel, Render, Docker, GitHub Actions, Jest, Playwright. Security: Scapy, plus Burp Suite, Nmap, Wireshark, Volatility3 and Ghidra from the profile's toolkit list. Routes: REST and JSON, ORM and SQL, migrations, CSP and headers, SSRF guards and row-level security, rate limits.">
</picture>

<details>
<summary><b>Survey notes:</b> where each landmark was found</summary>
<br>

| Region | Landmark | Found in |
|:--|:--|:--|
| Languages | TypeScript | DevVault, Arman's Devspace, CineRoulette, SnapURL |
| | JavaScript | NetScope, TripBoss, GitAtlas, GrabMedia, fsociety-web |
| | Python | SiteShield, NetScope, Disease Prediction |
| | Java | IndusTrust Bank, Student Management System |
| | SQL | the PostgreSQL projects below |
| Frontend | Next.js | DevVault, Arman's Devspace, CineRoulette |
| | React · Vite | SiteShield |
| | Tailwind CSS | CineRoulette |
| Backend | Spring Boot | IndusTrust Bank, Student Management System |
| | Node.js · Express | TripBoss, GrabMedia, SnapURL |
| | NestJS | CineRoulette |
| | FastAPI | SiteShield, Disease Prediction |
| | Celery | SiteShield |
| Data | PostgreSQL | DevVault, Arman's Devspace, SiteShield, CineRoulette, IndusTrust Bank, Student Management System |
| | Prisma | Arman's Devspace, CineRoulette |
| | Redis | SiteShield, CineRoulette |
| | Supabase | DevVault |
| | MongoDB | TripBoss |
| | Turso | SnapURL |
| Delivery & testing | Vercel | DevVault, Arman's Devspace, NetScope, CineRoulette, SnapURL, GitAtlas, Disease Prediction, fsociety-web |
| | Render | IndusTrust Bank, Student Management System, NetScope, Disease Prediction |
| | Docker | IndusTrust Bank, Disease Prediction |
| | GitHub Actions | Student Management System |
| | Jest | TripBoss |
| | Vitest · Playwright | Arman's Devspace |
| Security | Scapy | NetScope |
| | Burp Suite, Nmap, Wireshark, Volatility3, Ghidra | listed on this profile's own toolkit; not tied to a public repository, so drawn as hollow markers |

</details>

<br>

<a name="expeditions"></a>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/profile-readme-08/plate-expeditions-dark.svg">
  <img src="assets/profile-readme-08/plate-expeditions-light.svg" width="100%" alt="Plate IV: Field expeditions, six surveyed projects and the equipment they carried.">
</picture>

<p align="center">
  <a href="https://github.com/arman080325/DevVault"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/profile-readme-08/expedition-devvault-dark.svg"><img src="assets/profile-readme-08/expedition-devvault-light.svg" width="49%" alt="Expedition 01, DevVault, a knowledge system opened 16 November 2026. A personal knowledge vault for developers: paste a link from GitHub, YouTube, Instagram or the open web and it is captured with its metadata, organised and queued for later. Built with Next.js 15, TypeScript, Supabase and PostgreSQL. Deployed at devvault-nine.vercel.app."></picture></a>
  <a href="https://github.com/arman080325/arman-devspace"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/profile-readme-08/expedition-devspace-dark.svg"><img src="assets/profile-readme-08/expedition-devspace-light.svg" width="49%" alt="Expedition 02, Arman's Devspace, an engineering workspace opened 11 November 2026. It catalogues one hundred numbered software projects, each with its own roadmap, milestones and isolated workspace, laid out as a ten-by-ten grid. Built with Next.js 16, TypeScript, Prisma and PostgreSQL. Deployed at arman-devspace.vercel.app."></picture></a>
</p>
<p align="center">
  <sub><b>DevVault</b>: <a href="https://github.com/arman080325/DevVault">repository</a> · <a href="https://devvault-nine.vercel.app">live</a>
  &nbsp;&nbsp;│&nbsp;&nbsp;
  <b>Arman's Devspace</b>: <a href="https://github.com/arman080325/arman-devspace">repository</a> · <a href="https://arman-devspace.vercel.app">live</a></sub>
</p>

<p align="center">
  <a href="https://github.com/arman080325/SiteShield-Web"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/profile-readme-08/expedition-siteshield-dark.svg"><img src="assets/profile-readme-08/expedition-siteshield-light.svg" width="49%" alt="Expedition 03, SiteShield, a security monitor opened 19 June 2026 and in development. A multi-tenant monitor that inspects a site's security headers, TLS, DNS and cookie flags, then grades it from A to F and tracks the score over time. Built with React, FastAPI, PostgreSQL, Redis and Celery. Source on GitHub."></picture></a>
  <a href="https://github.com/arman080325/Network-packet-analyzer"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/profile-readme-08/expedition-netscope-dark.svg"><img src="assets/profile-readme-08/expedition-netscope-light.svg" width="49%" alt="Expedition 04, NetScope, network analysis opened 12 May 2026. Captures and dissects network traffic, flags scans, floods and spoofing, and scores each host for risk in a live browser dashboard. Built with Python, Scapy and WebSockets. Deployed at network-packet-analyzer-tan.vercel.app."></picture></a>
</p>
<p align="center">
  <sub><b>SiteShield</b>: <a href="https://github.com/arman080325/SiteShield-Web">repository</a>
  &nbsp;&nbsp;│&nbsp;&nbsp;
  <b>NetScope</b>: <a href="https://github.com/arman080325/Network-packet-analyzer">repository</a> · <a href="https://network-packet-analyzer-tan.vercel.app">live</a></sub>
</p>

<p align="center">
  <a href="https://github.com/arman080325/Full-Stack-Travel-Platform"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/profile-readme-08/expedition-tripboss-dark.svg"><img src="assets/profile-readme-08/expedition-tripboss-light.svg" width="49%" alt="Expedition 05, TripBoss, a travel platform opened 6 July 2026. Flight and hotel search with per-user saved trips, rebuilt from a static travel site into a Node, Express and MongoDB application with JWT sessions. Source only, not deployed yet."></picture></a>
  <a href="https://github.com/arman080325/cineroulette"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/profile-readme-08/expedition-cineroulette-dark.svg"><img src="assets/profile-readme-08/expedition-cineroulette-light.svg" width="49%" alt="Expedition 06, CineRoulette, a discovery app opened 11 July 2026. Set a mood and a filter or two, spin, and get one explained movie pick instead of another endless list. Built with Next.js, NestJS, Prisma, PostgreSQL and Redis. Deployed at cineroulette-web-nu.vercel.app."></picture></a>
</p>
<p align="center">
  <sub><b>TripBoss</b>: <a href="https://github.com/arman080325/Full-Stack-Travel-Platform">repository</a>
  &nbsp;&nbsp;│&nbsp;&nbsp;
  <b>CineRoulette</b>: <a href="https://github.com/arman080325/cineroulette">repository</a> · <a href="https://cineroulette-web-nu.vercel.app">live</a></sub>
</p>

<details>
<summary><b>The archive:</b> eight more surveyed sites</summary>
<br>

| Site | What it is | Stack | Links |
|:--|:--|:--|:--|
| **IndusTrust Bank** | A session-authenticated banking service with a double-entry ledger and row-locked transfers, rebuilt from a console JDBC app | Java · Spring Boot · PostgreSQL · Docker | [repo](https://github.com/arman080325/Banking-Management-System-Java) · [live](https://banking-management-system-java.onrender.com) |
| **Student Management System** | A student records platform with a REST API, rebuilt from a Java Swing and Oracle desktop app | Java · Spring Boot · PostgreSQL | [repo](https://github.com/arman080325/Student-Management-System-Java-Springboot) · [live](https://student-management-system-java-springboot.onrender.com) |
| **SnapURL** | A serverless URL shortener | TypeScript · Express · Turso | [repo](https://github.com/arman080325/SnapURL-Project) · [live](https://snapurl-project.vercel.app) |
| **GitAtlas** | A searchable Git command reference: commands, plain-English reasons and worked examples | JavaScript · HTML & CSS | [repo](https://github.com/arman080325/GitAtlas-Project) · [live](https://git-atlas-project.vercel.app) |
| **GrabMedia** | A media downloader for public Instagram and YouTube links | Node.js · Express | [repo](https://github.com/arman080325/GrabMedia-Project) · [live](https://arman080325.github.io/GrabMedia-Project/) |
| **Disease Prediction v2** | A symptom-based ML model with explanations, rebuilt from Streamlit into a FastAPI service | Python · FastAPI | [repo](https://github.com/arman080325/Disease-Prediction-Updated) · [live](https://disease-prediction-updated.vercel.app) |
| **fsociety-web** | A security-themed site with hand-built animated SVG panels | JavaScript · HTML & CSS | [repo](https://github.com/arman080325/fsociety-web) · [live](https://fsociety-web.vercel.app) |
| **Arman-Portfolio** | The portfolio this atlas points back to | TypeScript | [repo](https://github.com/arman080325/Arman-Portfolio) · [live](https://www.arman-portfolio.online/) |

</details>

<br>

<a name="constellation"></a>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/profile-readme-08/plate-constellation-dark.svg">
  <img src="assets/profile-readme-08/plate-constellation-light.svg" width="100%" alt="Plate V: Engineering constellation, technologies joined by the projects that use them together.">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/profile-readme-08/constellation-dark.svg">
  <img src="assets/profile-readme-08/constellation-light.svg" width="100%" alt="A star chart of 29 technologies grouped into Frontend, Languages, Backend, Delivery and testing, and Data, with Scapy for security. Lines join technologies used together in the same project, across 13 public projects. The brightest stars are PostgreSQL (6 projects), JavaScript (5), Vercel (5), TypeScript (4), Render (4), Next.js (3), Python (3) and Express (3).">
</picture>

<sub>Star size counts how many of the 13 surveyed projects use a technology; a line means two technologies shipped together in at least one project, and a heavier line means they did so more than once. It measures where the tools have been used, not how well.</sub>

<br><br>

<a name="frontier"></a>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/profile-readme-08/plate-frontier-dark.svg">
  <img src="assets/profile-readme-08/plate-frontier-light.svg" width="100%" alt="Plate VI: The active frontier, where the survey found fresh tracks.">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/profile-readme-08/frontier-dark.svg">
  <img src="assets/profile-readme-08/frontier-light.svg" width="100%" alt="A timeline of the 30 days before the survey on 2 December 2026, marking the 12 public repositories that received commits: GitAtlas-Project, sanjana-portfolio, GrabMedia-Project, fsociety-web, Stock-Trading-Platform, SiteShield-Web, Network-packet-analyzer, Mental-Health-Score, arman-devspace, Arman-Portfolio, DevVault and arman-learning-streak.">
</picture>

<sub>A snapshot, not a live feed: these are the last public push dates as surveyed on 2 December 2026. The plate changes only when the survey is rerun.</sub>

<br><br>

<a name="chronology"></a>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/profile-readme-08/plate-chronology-dark.svg">
  <img src="assets/profile-readme-08/plate-chronology-light.svg" width="100%" alt="Plate VII: Expedition chronology, the route so far by repository creation date.">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/profile-readme-08/chronology-dark.svg">
  <img src="assets/profile-readme-08/chronology-light.svg" width="100%" alt="The expedition route, dated by repository creation: February 2025 first public repository; May 2025 a Java Swing records app; June 2025 CI/CD and DevSecOps pipelines; September 2025 the static travel site TripBoss grew from; November 2025 a first ML model for symptom-based prediction; April 2026 DevTrackr, a learning progress tracker; May 2026 NetScope; June 2026 SiteShield; July 2026 the Spring Boot rebuilds of the bank and records platforms, and CineRoulette; August 2026 GitAtlas and SnapURL; November 2026 Arman's Devspace and DevVault.">
</picture>

<br>

<a name="workshop"></a>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/profile-readme-08/plate-workshop-dark.svg">
  <img src="assets/profile-readme-08/plate-workshop-light.svg" width="100%" alt="Plate VIII: The workshop, instruments carried on the expedition.">
</picture>

<details open>
<summary><b>Inventory</b></summary>
<br>

| Case | Instruments |
|:--|:--|
| **Languages** | Java · TypeScript · JavaScript · Python · SQL · HTML & CSS |
| **Frontend** | Next.js · React · Vite · Tailwind CSS |
| **Backend** | Spring Boot · Node.js · Express · NestJS · FastAPI · Celery |
| **Data** | PostgreSQL · Prisma · Supabase · Redis · MongoDB · Turso |
| **Delivery** | Vercel · Render · Docker · GitHub Actions |
| **Testing** | Jest · Supertest · Vitest · Playwright |
| **Security** | Scapy · Burp Suite · Nmap · Wireshark · Volatility3 · Ghidra |
| **Field kit** | Kali Linux · Windows 11 · Git |

</details>

<details>
<summary><b>Specimen AK-001:</b> the identification portrait as plain text</summary>
<br>

The seal on the cover is this text, drawn from the GitHub avatar at 48 columns. `scripts/build_field_atlas.py` samples the image, evens out its tones and maps each cell to one of ten characters, from a space for the lightest to `@` for the darkest.

```text
##**#+=++=     .   .. ....      =+===:    .  ...
*#++##*+=+: .. . .... ....  ..  .-====.     . ..
########%#*:             .  .  . =+=+=-..   ..
%%####%#+.                  .. .:-:+-:=.   .   .
%%%%%#=                       . . .- :+-..     .
%%%%+          .. .   .  ..:. ...    -+=:..  .
%%%-       :  ::  ....:::.::::...  ..:.: .. ..
%%-  .     ...:::::.:...::::::..  ...=== ......
%+ ...... .::..:::.:::::..:::::..... -:=-
%=:::..::.:::::-::--:-::::::::::.   .. =-    ...
%=----::.---.------------::::::.  ... -+:    ..
%+--------::----------------::-@=:... :+=.  ..
%%=-------:------------=%:#:::%@%#: . .:=:  . .
%%#=-----=-##=-:-----#==@%:#%%%%*%%=: . .=    ..
%%%%##==--%%%%#-.:::-=--%@@@@@@%+@@@%. :.-  ..
%%%%#%*------------%@----@@@@@@@@@@%%%==:   .
%%%**%#*=----------@@----%@@@#@@@@@@%%#*+:.   ..
%#%%%%%%%#+------------%@@@@@@@@@@@%%#%%%#=:. ..
###-=######*=---------%@@@@@@@@@@@%%#%@%%+:+#.
##-:=*##%#=####+----#@@@@@@@@@@@%%%+-%%%##%%=-.
+**####*-+%####**+**@@@@@@@@@@@@%+%@@@@%%%%%@@%-
***-*##= =#***#-*#**@@@@@@@@@@%@*=@@@%%%%%%%%%@@
```

</details>

<br>

<a name="return"></a>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/profile-readme-08/plate-return-dark.svg">
  <img src="assets/profile-readme-08/plate-return-light.svg" width="100%" alt="Plate IX: Return to base, where to find the explorer.">
</picture>

<a href="https://www.arman-portfolio.online/">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/profile-readme-08/footer-dark.svg">
  <img src="assets/profile-readme-08/footer-light.svg" width="100%" alt="Return to base. The expedition continues at arman-portfolio.online. A compass rose inside a seal reading Field Atlas, Edition 08, Arman Ahemad Khan, Bhubaneswar. Coordinates 20.2961 north, 85.8245 east. Surveyed 2 December 2026. End of atlas.">
</picture>
</a>

<p align="center">
  <a href="https://www.arman-portfolio.online/"><b>Portfolio</b></a>
  &nbsp;·&nbsp;
  <a href="https://github.com/arman080325">GitHub</a>
  &nbsp;·&nbsp;
  <a href="https://www.linkedin.com/in/arman-ahemad-khan">LinkedIn</a>
  &nbsp;·&nbsp;
  <a href="#cover">Back to the cover ↑</a>
</p>

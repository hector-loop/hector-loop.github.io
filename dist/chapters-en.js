"use strict";

window.fieldnotesChapterLabels = {
  en: {
    back: "Back to collection",
    notebook: "In pictures & film",
    photo: "Photo",
    enlarge: "Enlarge photograph",
    play: "Play film",
    externalVideo: "Watch on YouTube",
    video: "YouTube video",
    resource: "View resource",
    readMore: "Read more",
    readLess: "Show less",
    share: "Share this article",
    shareRecord: "Share this entry",
    copied: "Link copied",
    tags: "Category and tags",
    tagLists: "Tags",
    experienceTag: "Experience: {name}",
    articles: "Articles",
    chooseArticle: "Choose an article",
    allArticles: "All {n} articles",
  },
};

// A record has a title, the relevant fields below, and optional summary, points
// (a list of short lines shown as bullets), links and blocks.
// In list, timeline, tabs and gallery chapters, a record with an id opens directly at
// #chapter/<chapter>/<id>, and organizationLink: { href, label } turns the
// organization line into a link (label is its tooltip), e.g. to such a record.
// Blocks appear in order: { type: "text", text }, { type: "image", src, alt,
// caption, width? }, or { type: "youtube", videoId, title, caption, start? }.
// width is an optional largest display width in CSS pixels, for an image whose
// own text would otherwise show larger than the page's. start is an optional
// playback offset in seconds. showCaption: false on a
// youtube block hides the line under the film (caption and YouTube link).
// Set showMedia: false on a chapter to hide its "In pictures & film" section,
// showMediaLabel: false to hide only that section's label, showIntro: false to
// hide the line under the title, showEssay: false to hide its essay, and
// showRecords: false to hide its records section (headings and empty notes
// included). The content stays here either way. coverNotes adds paragraphs under the cover
// photo, like notes on a media item. shareRecords: true gives each record with an id a
// "Share this entry" link to its share page, <chapter>/<id>/<language>/, which
// node scripts/share-pages.mjs writes; in a gallery, that address opens the record.
window.fieldnotesChapters = {
  en: {
    "education-research": {
      title: "Education & research",
      summary: "Studies, research questions, and the papers that grew out of them.",
      intro: "An academic path told through the subjects studied, the questions they raised, and the publications that followed.",
      image: "media/education.jpg",
      alt: "Sunlight falls across long tables and shelves of books in a university library",
      caption: "In the reading room", coverLabel: "Library",
      media: [{
        id: "desk", label: "Research desk", type: "image", src: "media/research.jpg",
        alt: "A pen rests on open research notebooks filled with diagrams and notes",
        caption: "At the research desk",
      }, {
        id: "film", label: "Film", type: "youtube", videoId: "v3dO7PhYas4", poster: "media/oceans-video.jpg",
        title: "Our Oceans from Space", caption: "External film · NASA Goddard",
        notes: ["A view of the ocean from above. NASA Goddard explores how satellites help scientists study the ocean."],
        source: "https://science.nasa.gov/svs/our-oceans-from-space-101/", sourceLabel: "NASA film notes",
      }],
      showIntro: false, // hidden for now
      showMedia: false, // hidden for now
      showEssay: false, // hidden for now
      essayTitle: "From the syllabus to the paper",
      essay: [
        "A course title can tell you what was on the reading list. A margin note or a question carried into a final project can tell you what stayed with the reader, and sometimes that question becomes the one a paper sets out to answer.",
        "For a first reading of any paper here, start with that question. Then turn to a figure, passage, or observation that changed how the authors understood it. The citation and original paper let a reader take a closer look.",
      ],
      // "tabs" lists each group's records as tabs beside one open record. A tab's
      // label is `tab`, or else the record's institution, organization or title.
      layout: "tabs",
      // Newest first. In Programs & degrees, degrees come before other programs,
      // so the first tab, the one open by default, is the latest degree.
      groups: [{
        title: "Programs & degrees",
        empty: "Personal degree and institution details are being prepared.",
        fields: { institution: "Institution", degree: "Degree", subject: "Field of study", period: "Dates", location: "Location", project: "Thesis or capstone" },
        records: [{
          title: "MSc in Physics",
          institution: "National Taiwan University",
          period: "Aug 2009 – Feb 2012",
          location: "Taipei, Taiwan",
          points: [
            "Focused on computational physics and modeling.",
            "Co-authored 5 papers, published under my Chinese name, Shan-Ping Mao, and cited more than 2,000 times in total.",
          ],
        }, {
          title: "BSc in Mechanical Engineering",
          institution: "National Cheng Kung University",
          period: "Aug 2004 – Jul 2009",
          location: "Tainan, Taiwan",
        }, {
          id: "uiuc", // Studying English in the US, in Personal life, links here: #chapter/education-research/uiuc
          tab: "University of Illinois Urbana-Champaign",
          title: "Intensive English Program",
          institution: "University of Illinois Urbana-Champaign",
          period: "Oct 2017 – Sep 2018",
          location: "Champaign, Illinois, USA",
          points: ["Studied academic English at the advanced level: reading, research-paper writing, listening, speaking and formal presentations."],
        }],
      }, {
        title: "Selected publications",
        empty: "Personal publication details and links are being prepared.",
        fields: { authors: "Authors", venue: "Journal or conference", year: "Year", publicationType: "Publication type", doi: "DOI" },
        records: [{
          id: "q-chem-5", // the Q-Chem tag of Exploring with AI links here: #chapter/education-research/q-chem-5
          tab: "Q-Chem 5 · 2021",
          title: "Software for the frontiers of quantum chemistry: An overview of developments in the Q-Chem 5 package",
          year: "2021",
          summary: "An overview of the methods added in version 5 of Q-Chem, a widely used quantum chemistry package. Co-authored as one of the package’s contributors.",
          authors: "E. Epifanovsky, A. T. B. Gilbert, X. Feng, et al. (220 authors, including S.-P. Mao)",
          venue: "The Journal of Chemical Physics 155, 084801",
          publicationType: "Journal article",
          doi: "10.1063/5.0055522",
        }, {
          tab: "Q-Chem 4 · 2015",
          title: "Advances in molecular quantum chemistry contained in the Q-Chem 4 program package",
          year: "2015",
          summary: "An overview of the methods in version 4 of Q-Chem. Co-authored as one of the package’s contributors.",
          authors: "Y. Shao, Z. Gan, E. Epifanovsky, et al. (157 authors, including S.-P. Mao)",
          venue: "Molecular Physics 113, 184–215",
          publicationType: "Journal article",
          doi: "10.1080/00268976.2014.952696",
        }, {
          tab: "ωB97X-D3 · 2013",
          title: "Long-range corrected hybrid density functionals with improved dispersion corrections",
          year: "2013",
          summary: "Proposed long-range corrected hybrid density functionals with improved dispersion corrections, including ωB97X-D3.",
          authors: "Y.-S. Lin, G.-D. Li, S.-P. Mao, J.-D. Chai",
          venue: "Journal of Chemical Theory and Computation 9, 263–272",
          publicationType: "Journal article",
          doi: "10.1021/ct300715s",
        }, {
          tab: "PBE0-2 · 2012",
          title: "Seeking for reliable double-hybrid density functionals without fitting parameters: The PBE0-2 functional",
          year: "2012",
          summary: "Proposed PBE0-2, a double-hybrid density functional built without fitted parameters.",
          authors: "J.-D. Chai, S.-P. Mao",
          venue: "Chemical Physics Letters 538, 121–125",
          publicationType: "Journal article",
          doi: "10.1016/j.cplett.2012.04.045",
        }],
      }],
    },
    work: {
      title: "Work experience",
      summary: "Professional roles explored through projects, decisions, and contributions.",
      intro: "A closer look at professional work through the problems a team faced and the decisions that shaped a project.",
      image: "media/work.jpg",
      alt: "Natural light falling across a studio workspace",
      caption: "A place to work",
      showIntro: false, // hidden for now
      showMedia: false, // image is used only as the collection card cover
      showEssay: false, // hidden for now
      essayTitle: "The work behind a role",
      essay: [
        "A job title gives a project some context. The brief, an early sketch, or a decision made under a constraint can bring the actual work into view.",
        "A project story can also give credit where it belongs, distinguishing an individual contribution from what a team achieved together.",
      ],
      recordsTitle: "Roles & projects",
      empty: "Personal roles, employers, and project details are being prepared.",
      // "timeline" shows records on a centred rail, cards alternating left and right.
      // Each card shows period, title (or role), organization and summary; any other
      // field below appears under the summary. The year beside the dot comes from
      // `year`, or else the first four-digit number in `period`.
      layout: "timeline",
      fields: { role: "Role", organization: "Organization", period: "Dates", location: "Location", team: "Team", contribution: "Contribution", outcome: "Outcome", languages: "Programming languages" },
      // Newest first.
      // Exploring with AI tags articles with the eslite, SimplyLive, ITRI, Nogle and IGS entries: #chapter/work/<id>.
      records: [{
        id: "eslite",
        title: "Senior AI Engineer",
        organization: "eslite",
        period: "Nov 2023 – present",
        location: "Taipei, Taiwan",
        points: [
          "Raised the coupon redemption rate by 10% by identifying customer attributes (age, gender, clothing style) with a large vision-language model, validated through A/B testing.",
          "Analyzed in-store dwell time and interest zones with high accuracy by combining on-premise tracking with cloud-based person re-identification (Re-ID) models, building detailed interest profiles.",
        ],
        languages: "Python",
      }, {
        id: "simplylive",
        title: "Senior AI Engineer",
        organization: "SimplyLive",
        period: "Aug 2019 – Nov 2023",
        location: "Taipei, Taiwan",
        points: [
          "Led the development of SimplyLive’s first AI-powered product, e-Slomo, which generates smooth slow-motion video on the fly. It runs on Windows, Linux and AWS for real-time and offline use in broadcasting.",
          "Built an ice hockey assistant for offside calls that reached 90% accuracy, using state-of-the-art computer vision models fine-tuned on data labeled through Amazon’s workforce.",
        ],
        languages: "Python, C++",
        links: [{ href: "https://www.sportsvideo.org/2020/09/25/simplylive-releases-ai-powered-e-slomo-slow-motion-solution/", label: "Read about the e-Slomo launch" }],
      }, {
        id: "itri",
        title: "Deep Learning Engineer",
        organization: "Industrial Technology Research Institute (ITRI)",
        period: "Dec 2018 – Aug 2019",
        location: "Hsinchu, Taiwan",
        points: [
          "Improved license plate recognition accuracy by 20% in a street parking system by adding an auto-alignment model to the OCR process.",
          "Worked with the hardware team to set up equipment and collect data for PET bottle detection at a recycling plant, then led data labeling and trained a YOLOv3 model that raised efficiency and cut labor costs.",
        ],
        languages: "Python",
        links: [
          { href: "https://www.youtube.com/watch?v=tkdjEgEBgIk", label: "Watch: license plate recognition" },
          { href: "https://www.youtube.com/watch?v=wOLxO2dbjRQ", label: "Watch: plastic recycling automation" },
        ],
      }, {
        id: "nogle", // the math study group in Personal life links here: #chapter/work/nogle
        title: "Software Developer",
        organization: "Nogle",
        period: "Nov 2015 – Oct 2017",
        location: "Taipei, Taiwan",
        points: ["Made the virtual dressing room more realistic by optimizing mesh correlation and object dynamics algorithms for 3D-reconstructed clothes and accessories."],
        languages: "C++",
        links: [{ href: "https://style.me/", label: "Visit Style.me" }],
      }, {
        id: "igs", // the IGS pop dance club in Personal life links here: #chapter/work/igs
        title: "Game Developer",
        organization: "International Game System (IGS)",
        period: "Mar 2012 – Nov 2015",
        location: "Taipei, Taiwan",
        points: ["Developed custom physics simulation algorithms in Unity3D for sports and racing games on mobile and arcade platforms."],
        languages: "C++, C#",
      }],
    },
    volunteering: {
      title: "Volunteering",
      summary: "Community service through shared projects and the people involved.",
      intro: "Community work considered from the ground up, beginning with a local need and the people who came together around it.",
      image: "media/volunteering.jpg",
      alt: "Gloved hands caring for plants in a garden",
      caption: "Working in a garden",
      showIntro: false, // hidden for now
      showMedia: false, // image is used only as the collection card cover
      showEssay: false, // hidden for now
      essayTitle: "Start with the community",
      essay: [
        "A useful account of service begins with the community’s priorities. Who identified the need, and what kind of help did they ask for?",
        "With that context, even a small task has a place in the larger effort. A reflection can record what participants learned and what the community chose to carry forward.",
      ],
      recordsTitle: "Service & involvement",
      empty: "Personal volunteering and community partnership details are being prepared.",
      layout: "gallery", // square photo tiles; each opens the whole record
      shareRecords: true, // each record with an id has a share page (scripts/share-pages.mjs)
      fields: { initiative: "Initiative", organization: "Community partner", role: "Role", period: "Dates", contribution: "Contribution", reflection: "Reflection" },
      // Newest first. Copy a record to add another; leave out any field you don't need.
      // Every record follows one shape: id, period, title, organization, summary,
      // initiative and role, then a film or photos, then one link. The id (the same
      // in both languages) gives the record its address and share page:
      // after adding or editing a record, run node scripts/share-pages.mjs.
      records: [{
        id: "icrt-radio",
        title: "Mom, I’m on the radio!",
        organization: "Taiwan Foundation for Rare Disorders",
        period: "Dec 2, 2026",
        summary: "My wife and I went on ICRT for the Taiwan Foundation for Rare Disorders. I grew up groaning my way through English with this station, and today I made my on-air debut 🤣. What an honor!",
        blocks: [{
          type: "image", src: "media/icrt-photo.jpg",
          alt: "In the ICRT studio, under a red ON AIR sign and an orange ICRT FM banner, a guest in headphones and a tan jacket speaks into a microphone. On the right, a host in headphones and a grey hoodie sits at an orange microphone beside a screen showing a sound wave, and at the left edge someone listens with a smile, chin resting on clasped hands.",
          caption: "In the ICRT studio",
        }, {
          type: "audio", src: "media/icrt-radio.m4a",
          caption: "Listen to the ICRT segment",
        }],
      }, {
        id: "night-market-exhibition",
        title: "Let’s Go to the Night Market: TFRD 2026 Creative Arts Exhibition",
        organization: "Taiwan Foundation for Rare Disorders",
        period: "Oct 17, 2026",
        summary: "TFRD’s 2026 creative arts exhibition, where people with rare diseases painted the bustling Taiwanese night markets they dream of. It ran at the National Chiang Kai-shek Memorial Hall from Oct 15 to Nov 26, 2026.",
        initiative: "TFRD Translation Club",
        role: "English tour guide at the opening",
        blocks: [{
          type: "image", src: "media/night-market-exhibition.jpg",
          alt: "Holding a microphone, I talk to visitors between two large, colorful paintings of night markets. The one on the left shows a crowded street under a crescent moon and a red banner reading “打狗夜市”.",
          caption: "Guiding visitors in English at the opening",
        }],
        links: [{ href: "https://www.tfrd.org.tw/tfrd/news/content/id/3804", label: "Read the exhibition notice on TFRD’s site (in Chinese)" }],
      }, {
        id: "welfare-center-video",
        title: "TFRD Welfare Center English introduction",
        organization: "Taiwan Foundation for Rare Disorders",
        period: "Dec 2025",
        summary: "An English video tour of TFRD’s Welfare Center, showing its facilities and the thinking behind each space.",
        initiative: "TFRD Translation Club",
        role: "On-camera guide",
        blocks: [{
          type: "youtube", videoId: "eRb6HS6_7lc", start: 428, poster: "media/volunteering-video.jpg",
          title: "TFRD Welfare Center English introduction", caption: "Long version · playback starts at 7:08",
          showCaption: false, // the link below the film points to YouTube instead
        }],
        links: [{ href: "https://www.youtube.com/watch?v=eRb6HS6_7lc&t=428s", label: "Watch on YouTube (my part starts at 7:08)" }],
      }, {
        id: "nana-dreamland",
        title: "Firefly Story Island I (2): Nana’s Dreamland",
        organization: "Taiwan Foundation for Rare Disorders",
        period: "Oct 2024",
        summary: "The English edition of a picture book and audiobook in TFRD’s Firefly Story Island series, which introduces children to rare diseases through stories.",
        initiative: "TFRD Translation Club",
        role: "English audio recording",
        blocks: [{
          type: "image", src: "media/nana-dreamland.jpg",
          alt: "In a green-screen studio, I sit at a wooden table in a navy cap, turning to my left, with a boom-arm microphone in front of me. A woman with long hair leans over on the left, someone in headphones sits with their back to the camera, and the person on the right, holding a plush toy, has a 😊 emoji over their face.",
          caption: "Recording the English edition in the studio",
        }, {
          type: "audio", src: "media/nana-dreamland.m4a",
          caption: "Listen to the English audiobook",
        }],
        links: [{ href: "https://www.tfrd2.org.tw/tfrd_eng/index.php/tfrd3/content/id/25", label: "View the book on TFRD’s site" }],
      }],
    },
    "personal-life": {
      title: "Personal life",
      summary: "Everyday scenes, places, and small details worth remembering.",
      intro: "A notebook for life outside work and study, from a field below the mountains to the sea at dusk.",
      image: "media/evening-mountains.jpg", alt: "Green mountains rise behind a low building with outdoor seating and a few palm trees, beyond a freshly mown field under a blue sky with white clouds.",
      caption: "Toward the mountains", coverLabel: "Mountains",
      showIntro: false, // the intro is shown under the cover photo instead
      showMedia: false, // hidden for now
      showMediaLabel: false, // hidden for now
      coverNotes: ["A notebook for life outside work and study, from a field below the mountains to the sea at dusk."],
      media: [{
        id: "coast", label: "Sea", type: "image", src: "media/evening-sea.jpg",
        alt: "A coconut palm against pink clouds and a pale blue sky, above a calm sea and low coastal shrubs at dusk.",
        caption: "Toward the sea",
        notes: ["Ten minutes later, turning around to face the sea."],
      }],
      showEssay: false, // hidden for now
      essayTitle: "A moment on the page",
      essay: ["A photograph holds the light on a table or the shape of a distant ridge. A few lines alongside it can keep the sound of the room, a passing thought, or what first drew the eye."],
      recordsTitle: "Everyday stories", empty: "Personal stories and snapshots will appear here.",
      layout: "gallery", // square photo tiles; each opens the whole story
      fields: { place: "Place", subject: "Subject", reflection: "Reflection" },
      // Newest first.
      records: [{
        title: "Diagnosed with multiple sclerosis",
        organization: "Taipei Veterans General Hospital",
        period: "Dec 30, 2021",
        summary: "A one-in-ten-thousand MS diagnosis, and life was forced to take a turn. But because of it, I joined the Taiwan Foundation for Rare Disorders, took part in plenty of volunteer work alongside others, and saw another, beautiful side of the world.",
        summaryLinks: [{ text: "volunteer work", href: "#chapter/volunteering" }],
        blocks: [{
          type: "image", src: "media/brain-mri.jpg",
          alt: "An axial MRI scan of my brain from Dec 30, 2021. Two small bright spots near the middle, one on each side, are circled in cyan and labeled A and B. A note at the bottom, in Chinese, says the circles were suggested by AI and that the left of the image is the patient’s right.",
        }],
      }, {
        title: "Studying English in the US",
        organization: "University of Illinois Urbana-Champaign",
        organizationLink: { href: "#chapter/education-research/uiuc", label: "See the Intensive English Program in Education & research" },
        period: "Oct 2017 – Sep 2018",
        summary: "Between jobs, I went to the US to improve my English and enjoyed the cultural exchange between people from different countries.",
        blocks: [{
          type: "image", src: "media/brooklyn-bridge.jpg",
          alt: "On a sunny day beneath the Brooklyn Bridge, four of us jump and dance on the riverside boardwalk, with padlocks hanging on the railing and the East River behind. I’m second from the left, laughing, in a brown beanie and a black hooded jacket; the other three have a 🤩 emoji over their faces.",
        }],
      }, {
        title: "Math study group",
        organization: "Nogle",
        organizationLink: { href: "#chapter/work/nogle", label: "See my role at Nogle in Work experience" },
        period: "Nov 2015 – Oct 2017",
        summary: "While at Nogle, I started a math study group with colleagues to encourage technical exchange, and we shared what we learned with one another.",
        blocks: [{
          type: "image", src: "media/math-study-group.jpg",
          alt: "A whiteboard in a small meeting room is covered with tensor analysis equations, with topics such as Tensor Def., Tensor Product, Basis, Contraction and Tensor Field listed on the right. Five people sit in front of it: I’m second from the right, in a navy knit hoodie, holding up a tablet playing a recorded lecture. The other four have a 🥸 emoji over their faces, and the second from the left gives a thumbs-up.",
        }],
      }, {
        title: "Pop dance club",
        organization: "Nogle",
        organizationLink: { href: "#chapter/work/nogle", label: "See my role at Nogle in Work experience" },
        period: "Nov 2015 – Oct 2017",
        summary: "At Nogle, I also started a pop dance club to bring colleagues from different departments closer and give everyone a chance to stretch and unwind after a long day at their desks.",
        blocks: [{
          type: "image", src: "media/pop-dance-club.jpg", position: "70% 50%", // keeps me in the square tile
          alt: "A still from a video of a club session: a group of people dance in a room with blue carpet, with cardboard boxes and odds and ends along the walls. I’m in front, in a black T-shirt and khaki trousers; everyone else has a 😄 emoji over their face.",
        }],
      }, {
        title: "Pop dance club",
        organization: "International Game System (IGS)",
        organizationLink: { href: "#chapter/work/igs", label: "See my role at IGS in Work experience" },
        period: "Mar 2012 – Nov 2015",
        summary: "At IGS, I started a pop dance club as well, and we put on two showcases that gave departments with little day-to-day contact a rare chance to get together.",
        blocks: [{
          type: "image", src: "media/igs-pop-dance-club.jpg", position: "75% 50%", // keeps me in the square tile
          alt: "On an indoor basketball court, a group in white POP DANCE T-shirts, with plaid shirts tied around their waists, dance together beneath the hoop. I’m second from the right, in red-and-white sneakers; everyone else has a 😎 emoji over their face.",
        }],
      }],
    },
  },
};

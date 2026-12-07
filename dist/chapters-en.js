"use strict";

window.fieldnotesChapterLabels = {
  en: {
    back: "Back to collection",
    imageCredit: "AI-generated illustration",
    notebook: "In pictures & film",
    photo: "Photo",
    enlarge: "Enlarge photograph",
    play: "Play film",
    externalVideo: "Watch on YouTube",
    video: "YouTube video",
    resource: "View resource",
  },
};

// A record has a title, the relevant fields below, and optional summary, points
// (a list of short lines shown as bullets), links and blocks.
// Blocks appear in order: { type: "text", text }, { type: "image", src, alt,
// caption }, or { type: "youtube", videoId, title, caption, start? }.
// start is an optional playback offset in seconds. showCaption: false on a
// youtube block hides the line under the film (caption and YouTube link).
// Set showMedia: false on a chapter to hide its "In pictures & film" section,
// showMediaLabel: false to hide only that section's label, showIntro: false to
// hide the line under the title, showEssay: false to hide its essay, and
// showRecords: false to hide its records section (headings and empty notes
// included). The content stays here either way. coverNotes adds paragraphs under the cover
// photo, like notes on a media item.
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
        caption: "At the research desk", credit: "AI-generated illustration",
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
      // Sample records for the template: replace them with your own, newest first.
      groups: [{
        title: "Programs & degrees",
        empty: "Personal degree and institution details are being prepared.",
        fields: { institution: "Institution", degree: "Degree", subject: "Field of study", period: "Dates", project: "Thesis or capstone" },
        records: [{
          title: "MSc in Marine Ecology",
          institution: "Westbrook University",
          period: "2019 – 2021",
          points: [
            "Compared how seagrass meadows in three bays recovered after back-to-back storms.",
            "Planned and led a dive survey across three seasons.",
          ],
          project: "Seagrass recovery after repeated coastal storms",
        }, {
          title: "BSc in Environmental Science",
          institution: "Lakeside College",
          period: "2015 – 2019",
          points: [
            "Took coursework in ecological statistics and GIS.",
            "Worked two years as a teaching assistant at the department’s field camp.",
          ],
          project: "Mapping urban tree cover from aerial photographs",
        }, {
          title: "Certificate in Scientific Diving",
          institution: "Harbor Dive Academy",
          period: "2018",
          points: ["Trained in underwater transects, sampling and dive safety."],
        }],
      }, {
        title: "Selected publications",
        empty: "Personal publication details and links are being prepared.",
        fields: { authors: "Authors", venue: "Journal or conference", year: "Year", publicationType: "Publication type", doi: "DOI" },
        records: [{
          tab: "Seagrass recovery · 2022",
          title: "Seagrass meadow recovery after repeated coastal storms",
          year: "2022",
          summary: "Four years of monitoring in three bays showed that sediment stability predicted recovery better than storm strength.",
          authors: "A. Chen, R. Patel, M. Okafor",
          venue: "Journal of Coastal Ecology",
          publicationType: "Journal article",
        }, {
          tab: "Tree cover mapping · 2020",
          title: "Estimating urban tree cover from low-cost aerial photographs",
          year: "2020",
          summary: "A classifier trained on phone-grade aerial images came close to commercial satellite imagery in accuracy.",
          authors: "A. Chen, L. Moreau",
          venue: "Proceedings of the Urban Remote Sensing Workshop",
          publicationType: "Conference paper",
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
      showMediaLabel: false, // hidden for now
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
      fields: { role: "Role", organization: "Organization", period: "Dates", team: "Team", contribution: "Contribution", outcome: "Outcome" },
      // Sample records for the template: replace them with your own, newest first.
      records: [{
        title: "Lead Product Designer",
        organization: "Harbor & Pine Studio",
        period: "2023 – present",
        summary: "Leads design for a field-research app used by small conservation teams, from the first interviews to the shipped release.",
        team: "Five designers and engineers",
        outcome: "Adopted by three partner organizations in its first year",
      }, {
        title: "Product Designer",
        organization: "Lumen Labs",
        period: "2020 – 2023",
        summary: "Redesigned onboarding for a scheduling tool and set up the team’s first shared component library.",
        outcome: "Onboarding cut from seven steps to three",
      }, {
        title: "UX Researcher",
        organization: "City Library Network",
        period: "2018 – 2020",
        summary: "Ran interviews and usability studies that shaped a new catalogue search across twelve branches.",
      }, {
        title: "Junior Designer",
        organization: "Northfield Print Co.",
        period: "2016 – 2018",
        summary: "Designed posters, visitor guides and wayfinding for local museums and festivals.",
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
      fields: { initiative: "Initiative", organization: "Community partner", role: "Role", period: "Dates", contribution: "Contribution", reflection: "Reflection" },
      // Newest first. Copy a record to add another; leave out any field you don't need.
      records: [{
        title: "TFRD Welfare Center English introduction",
        organization: "Taiwan Foundation for Rare Disorders",
        blocks: [{
          type: "youtube", videoId: "eRb6HS6_7lc", start: 427, poster: "media/volunteering-video.jpg",
          title: "TFRD Welfare Center English introduction", caption: "Long version · playback starts at 7:07",
          showCaption: false, // hidden for now
        }],
      }],
    },
    "personal-life": {
      title: "Personal life",
      summary: "Everyday scenes, places, and small details worth remembering.",
      intro: "A notebook for life outside work and study, from a quiet corner of a café to a view along the coast.",
      image: "media/personal-life.jpg", alt: "A coffee cup, pocket notebook, and small camera on a sunlit café table.",
      caption: "A seat by the window", coverLabel: "Café",
      showIntro: false, // the intro is shown under the cover photo instead
      showMediaLabel: false, // hidden for now
      coverNotes: ["A notebook for life outside work and study, from a quiet corner of a café to a view along the coast."],
      media: [{
        id: "coast", label: "Coastline", type: "image", src: "media/hero.jpg",
        alt: "Layered green mountains descend into a blue sea beneath a hazy sky.",
        caption: "Where mountains meet the sea", credit: "Illustrative image · AI-generated",
        notes: [
          "Look along the ridge from left to right. The nearest slope has texture and shadow. Further along the coast, the folds grow softer until the last headland nearly disappears into the sky.",
          "The line between land and water gives the eye a path through the image. Follow it back toward the foreground and details that were easy to overlook come into focus."
        ],
      }],
      showEssay: false, // hidden for now
      showRecords: false, // hidden for now
      essayTitle: "A moment on the page",
      essay: ["A photograph holds the light on a table or the shape of a distant ridge. A few lines alongside it can keep the sound of the room, a passing thought, or what first drew the eye."],
      recordsTitle: "Everyday stories", empty: "Personal stories and snapshots will appear here.",
      fields: { place: "Place", subject: "Subject", reflection: "Reflection" },
      records: [],
    },
  },
};

// Written by hmspeak.fit.write_fitdata(): do not edit by hand.
// A small table of ways to make speech. Each fact says how it is known: measured on
// this series' machine, sourced from the owner's documents, or unverified (v is null).
export const FIT = {
 "readOn": "2026-12-24",
 "machine": "an Apple M1 Pro laptop, CPU only",
 "languages": {
  "en": "English",
  "es": "Spanish",
  "hi": "Hindi",
  "ja": "Japanese",
  "yo": "Yoruba"
 },
 "constraints": [
  {
   "key": "offline",
   "kind": "switch",
   "label": "Must work with no network",
   "short": "no network"
  },
  {
   "key": "keep",
   "kind": "switch",
   "label": "Text must stay on your own machines",
   "short": "text stays"
  },
  {
   "key": "nogpu",
   "kind": "switch",
   "label": "Must run without a graphics card",
   "short": "no graphics card"
  },
  {
   "key": "wait",
   "kind": "limit",
   "label": "Longest wait for the first audio",
   "short": "wait",
   "unit": "ms"
  },
  {
   "key": "space",
   "kind": "limit",
   "label": "Largest download you can store",
   "short": "download",
   "unit": "MB"
  },
  {
   "key": "language",
   "kind": "choice",
   "label": "Language",
   "short": "language"
  },
  {
   "key": "person",
   "kind": "switch",
   "label": "Must speak in one named person's voice, with their consent",
   "short": "a person's voice"
  },
  {
   "key": "fix",
   "kind": "switch",
   "label": "Must let you fix a pronunciation by hand",
   "short": "fix a word"
  },
  {
   "key": "sell",
   "kind": "switch",
   "label": "Must be allowed in a product you sell",
   "short": "commercial use"
  }
 ],
 "orders": [
  {
   "id": "listed",
   "name": "as listed"
  },
  {
   "id": "evidence",
   "name": "most measured facts first"
  },
  {
   "id": "space",
   "name": "smallest download first"
  },
  {
   "id": "wait",
   "name": "shortest wait first"
  }
 ],
 "start": {
  "offline": false,
  "keep": false,
  "nogpu": false,
  "wait": null,
  "space": null,
  "language": "en",
  "person": false,
  "fix": false,
  "sell": false
 },
 "options": [
  {
   "id": "espeak",
   "name": "eSpeak NG 1.52.0",
   "short": "eSpeak NG",
   "kind": "rules, no neural network; runs on the device",
   "who": "an open project; screen readers bundle it",
   "caveat": "Its own README says the speech is not as natural as voices built from recordings. A filter cannot hear that.",
   "facts": {
    "offline": {
     "v": true,
     "how": "measured",
     "say": "an installed program; it spoke the test sentences here with nothing downloaded",
     "ask": ""
    },
    "keep": {
     "v": true,
     "how": "measured",
     "say": "runs on your machine",
     "ask": ""
    },
    "nogpu": {
     "v": true,
     "how": "measured",
     "say": "ran on a CPU",
     "ask": ""
    },
    "wait": {
     "v": 15,
     "how": "measured",
     "say": "15 ms for a 45-character sentence (28 ms the first time) on an Apple M1 Pro laptop, CPU only",
     "ask": ""
    },
    "space": {
     "v": 24.2,
     "how": "measured",
     "say": "24.2 MB of data in the copy installed here, all languages together",
     "ask": ""
    },
    "language": {
     "en": {
      "v": true,
      "how": "measured",
      "say": "spoke the English test sentences here",
      "ask": ""
     },
     "es": {
      "v": true,
      "how": "sourced",
      "say": "in the voice list of the installed copy; not listened to",
      "ask": ""
     },
     "hi": {
      "v": true,
      "how": "sourced",
      "say": "in the voice list of the installed copy; not listened to",
      "ask": ""
     },
     "ja": {
      "v": true,
      "how": "sourced",
      "say": "in the voice list of the installed copy; not listened to",
      "ask": ""
     },
     "yo": {
      "v": false,
      "how": "sourced",
      "say": "no Yoruba voice in the list of version 1.52.0",
      "ask": ""
     }
    },
    "person": {
     "v": false,
     "how": "sourced",
     "say": "its voices are made by rules, not from a person's recordings",
     "ask": ""
    },
    "fix": {
     "v": true,
     "how": "sourced",
     "say": "accepts SSML mark-up, by its own account not completely",
     "ask": ""
    },
    "sell": {
     "v": true,
     "how": "sourced",
     "say": "GPL version 3 or later: selling is allowed, and shipping the program inside a product brings the licence's sharing terms",
     "ask": ""
    }
   }
  },
  {
   "id": "piper",
   "name": "Piper, voice en_US-ljspeech-high",
   "short": "Piper",
   "kind": "a small neural model; runs on the device",
   "who": "an open project, built for a home assistant",
   "caveat": "Timed here on a laptop. On a Raspberry Pi its makers report 1.6 seconds of speech for each second of work, with medium-quality voices; this voice is a high-quality one.",
   "facts": {
    "offline": {
     "v": true,
     "how": "measured",
     "say": "spoke the test sentences here from one local file",
     "ask": ""
    },
    "keep": {
     "v": true,
     "how": "measured",
     "say": "runs on your machine",
     "ask": ""
    },
    "nogpu": {
     "v": true,
     "how": "measured",
     "say": "ran on a CPU",
     "ask": ""
    },
    "wait": {
     "v": 442,
     "how": "measured",
     "say": "442 ms for a 45-character sentence (538 ms the first time) on an Apple M1 Pro laptop, CPU only",
     "ask": ""
    },
    "space": {
     "v": 114.2,
     "how": "measured",
     "say": "one voice file of 114.2 MB",
     "ask": ""
    },
    "language": {
     "en": {
      "v": true,
      "how": "measured",
      "say": "spoke the English test sentences here",
      "ask": ""
     },
     "es": {
      "v": null,
      "how": "unverified",
      "say": "this voice speaks US English only; Piper's other voices were not checked here",
      "ask": "look for a Piper voice in Spanish and listen to it"
     },
     "hi": {
      "v": null,
      "how": "unverified",
      "say": "this voice speaks US English only; Piper's other voices were not checked here",
      "ask": "look for a Piper voice in Hindi and listen to it"
     },
     "ja": {
      "v": null,
      "how": "unverified",
      "say": "this voice speaks US English only; Piper's other voices were not checked here",
      "ask": "look for a Piper voice in Japanese and listen to it"
     },
     "yo": {
      "v": null,
      "how": "unverified",
      "say": "this voice speaks US English only; Piper's other voices were not checked here",
      "ask": "look for a Piper voice in Yoruba and listen to it"
     }
    },
    "person": {
     "v": false,
     "how": "sourced",
     "say": "one fixed voice, trained on one reader's public-domain recordings",
     "ask": ""
    },
    "fix": {
     "v": null,
     "how": "unverified",
     "say": "it turns text into sounds with eSpeak NG; a way to hand it your own sounds was not checked",
     "ask": "check whether it accepts phonemes you write yourself"
    },
    "sell": {
     "v": true,
     "how": "sourced",
     "say": "the program is GPL version 3 or later, with the same sharing terms as eSpeak NG; the voice's recordings are public domain",
     "ask": ""
    }
   }
  },
  {
   "id": "kokoro",
   "name": "Kokoro-82M 1.0, ONNX files",
   "short": "Kokoro",
   "kind": "a small neural model; runs on the device",
   "who": "one developer's open weights; other companies host them too",
   "caveat": "Its card says it rushes on long passages, and that languages other than English are thin.",
   "facts": {
    "offline": {
     "v": true,
     "how": "measured",
     "say": "spoke the test sentences here from two local files",
     "ask": ""
    },
    "keep": {
     "v": true,
     "how": "measured",
     "say": "runs on your machine",
     "ask": ""
    },
    "nogpu": {
     "v": true,
     "how": "measured",
     "say": "ran on a CPU",
     "ask": ""
    },
    "wait": {
     "v": 632,
     "how": "measured",
     "say": "632 ms for a 45-character sentence (1642 ms the first time) on an Apple M1 Pro laptop, CPU only",
     "ask": ""
    },
    "space": {
     "v": 353.7,
     "how": "measured",
     "say": "353.7 MB: the full-precision weights and the voices file",
     "ask": ""
    },
    "language": {
     "en": {
      "v": true,
      "how": "measured",
      "say": "spoke the English test sentences here",
      "ask": ""
     },
     "es": {
      "v": true,
      "how": "sourced",
      "say": "one of its 8 languages; its card calls the others thin beside English",
      "ask": ""
     },
     "hi": {
      "v": true,
      "how": "sourced",
      "say": "one of its 8 languages; its card calls the others thin beside English",
      "ask": ""
     },
     "ja": {
      "v": true,
      "how": "sourced",
      "say": "one of its 8 languages; its card calls the others thin beside English",
      "ask": ""
     },
     "yo": {
      "v": false,
      "how": "sourced",
      "say": "not among its 8 languages",
      "ask": ""
     }
    },
    "person": {
     "v": false,
     "how": "sourced",
     "say": "54 voices ship with it; it does not clone",
     "ask": ""
    },
    "fix": {
     "v": true,
     "how": "sourced",
     "say": "the ONNX files take sounds, not spelling, so you can write a word's sounds yourself",
     "ask": ""
    },
    "sell": {
     "v": true,
     "how": "sourced",
     "say": "Apache-2.0, code and weights",
     "ask": ""
    }
   }
  },
  {
   "id": "qwen",
   "name": "Qwen3-TTS-12Hz-1.7B",
   "short": "Qwen3-TTS",
   "kind": "a large open model; runs on your own server",
   "who": "a large lab's open weights",
   "caveat": "Not run for this series. Every cell is its authors' statement, and they do not name their test hardware.",
   "facts": {
    "offline": {
     "v": true,
     "how": "sourced",
     "say": "its weights can be downloaded, so no network is needed afterwards; not run here",
     "ask": ""
    },
    "keep": {
     "v": true,
     "how": "sourced",
     "say": "runs on a server you control",
     "ask": ""
    },
    "nogpu": {
     "v": null,
     "how": "unverified",
     "say": "its authors publish no memory need and no test hardware",
     "ask": "try it on the machine you have and time one sentence"
    },
    "wait": {
     "v": null,
     "how": "unverified",
     "say": "its authors report 101 ms to a first packet of audio, on hardware they do not name, and the released package does not stream",
     "ask": "time one sentence on your own server"
    },
    "space": {
     "v": 4500,
     "how": "sourced",
     "say": "about 4.5 GB: 3.8 GB of weights and a 0.7 GB tokenizer",
     "ask": ""
    },
    "language": {
     "en": {
      "v": true,
      "how": "sourced",
      "say": "one of its 10 languages",
      "ask": ""
     },
     "es": {
      "v": true,
      "how": "sourced",
      "say": "one of its 10 languages",
      "ask": ""
     },
     "hi": {
      "v": false,
      "how": "sourced",
      "say": "not among its 10 languages",
      "ask": ""
     },
     "ja": {
      "v": true,
      "how": "sourced",
      "say": "one of its 10 languages",
      "ask": ""
     },
     "yo": {
      "v": false,
      "how": "sourced",
      "say": "not among its 10 languages",
      "ask": ""
     }
    },
    "person": {
     "v": true,
     "how": "sourced",
     "say": "clones from a 3-second sample, on its Base checkpoints",
     "ask": ""
    },
    "fix": {
     "v": null,
     "how": "unverified",
     "say": "no way to give it a word's sounds was found in its documents",
     "ask": "ask whether it accepts phonemes, or test a respelling"
    },
    "sell": {
     "v": true,
     "how": "sourced",
     "say": "Apache-2.0, code and weights",
     "ask": ""
    }
   }
  },
  {
   "id": "polly",
   "name": "Amazon Polly",
   "short": "Polly",
   "kind": "a hosted service; you send text and receive audio",
   "who": "one company makes the model, hosts it and sells it",
   "caveat": "Nothing to install, and the provider can change voices and prices.",
   "facts": {
    "offline": {
     "v": false,
     "how": "sourced",
     "say": "a web service",
     "ask": ""
    },
    "keep": {
     "v": false,
     "how": "sourced",
     "say": "the text is sent to the provider",
     "ask": ""
    },
    "nogpu": {
     "v": true,
     "how": "sourced",
     "say": "nothing runs on your side",
     "ask": ""
    },
    "wait": {
     "v": null,
     "how": "unverified",
     "say": "not timed: this series makes no paid calls, and the wait depends on your network",
     "ask": "time 20 requests from where your listeners are"
    },
    "space": {
     "v": 0,
     "how": "sourced",
     "say": "nothing to store",
     "ask": ""
    },
    "language": {
     "en": {
      "v": true,
      "how": "sourced",
      "say": "language code en-US in its interface reference",
      "ask": ""
     },
     "es": {
      "v": true,
      "how": "sourced",
      "say": "language code es-ES in its interface reference",
      "ask": ""
     },
     "hi": {
      "v": true,
      "how": "sourced",
      "say": "language code hi-IN in its interface reference",
      "ask": ""
     },
     "ja": {
      "v": true,
      "how": "sourced",
      "say": "language code ja-JP in its interface reference",
      "ask": ""
     },
     "yo": {
      "v": false,
      "how": "sourced",
      "say": "no Yoruba among the 42 language codes in its interface reference",
      "ask": ""
     }
    },
    "person": {
     "v": null,
     "how": "unverified",
     "say": "a custom voice is offered to approved customers only; nobody here can say whether you would be approved",
     "ask": "apply to the provider"
    },
    "fix": {
     "v": true,
     "how": "sourced",
     "say": "accepts SSML mark-up and named pronunciation lexicons",
     "ask": ""
    },
    "sell": {
     "v": null,
     "how": "unverified",
     "say": "its service terms were not read for this series",
     "ask": "read the service terms for your use"
    }
   }
  },
  {
   "id": "mms",
   "name": "MMS-TTS, one checkpoint a language",
   "short": "MMS-TTS",
   "kind": "open weights under a research licence; run them yourself",
   "who": "a large lab's research release, in 1,107 languages",
   "caveat": "Trained on readings of religious texts, often by one male speaker a language, by its authors' account.",
   "facts": {
    "offline": {
     "v": true,
     "how": "sourced",
     "say": "each checkpoint can be downloaded; not run here",
     "ask": ""
    },
    "keep": {
     "v": true,
     "how": "sourced",
     "say": "runs on a machine you control",
     "ask": ""
    },
    "nogpu": {
     "v": null,
     "how": "unverified",
     "say": "not run here",
     "ask": "run one checkpoint on your CPU and time a sentence"
    },
    "wait": {
     "v": null,
     "how": "unverified",
     "say": "not run here",
     "ask": "time the first sentence on your machine"
    },
    "space": {
     "v": 145,
     "how": "sourced",
     "say": "145 MB for one language's checkpoint, as the model hub lists it",
     "ask": ""
    },
    "language": {
     "en": {
      "v": true,
      "how": "sourced",
      "say": "checkpoint mms-tts-eng is on the model hub",
      "ask": ""
     },
     "es": {
      "v": true,
      "how": "sourced",
      "say": "checkpoint mms-tts-spa is on the model hub",
      "ask": ""
     },
     "hi": {
      "v": true,
      "how": "sourced",
      "say": "checkpoint mms-tts-hin is on the model hub",
      "ask": ""
     },
     "ja": {
      "v": null,
      "how": "unverified",
      "say": "no public checkpoint was found under the name mms-tts-jpn",
      "ask": "search the model hub's list for Japanese"
     },
     "yo": {
      "v": true,
      "how": "sourced",
      "say": "checkpoint mms-tts-yor; a 2026 study found it one of two intelligible Yoruba systems out of four",
      "ask": ""
     }
    },
    "person": {
     "v": null,
     "how": "unverified",
     "say": "one voice a language; no cloning is documented",
     "ask": "read the model card"
    },
    "fix": {
     "v": null,
     "how": "unverified",
     "say": "no way to give it a word's sounds was checked",
     "ask": "test a respelling of the word"
    },
    "sell": {
     "v": false,
     "how": "sourced",
     "say": "CC BY-NC 4.0: free to download, closed to commercial use",
     "ask": ""
    }
   }
  }
 ],
 "workloads": [
  {
   "id": "screen",
   "name": "Screen reader",
   "task": "Read every menu, message and page aloud, at a speed the listener sets, starting the moment a key is pressed.",
   "failure": "A natural voice that starts late, skips a word or blurs when sped up.",
   "criterion": "The listening rate: the fastest speed at which a listener still answers questions about what was said. The 150 ms wait is this page's guess; no published limit was found.",
   "basis": "hypothesis",
   "needs": {
    "offline": true,
    "keep": true,
    "nogpu": true,
    "wait": 150,
    "space": null,
    "language": "en",
    "person": false,
    "fix": false,
    "sell": false
   },
   "next": "Raise the speed until you miss words, in the way the listening-rate study did, and count the words that go missing.",
   "link": "listen",
   "ask": "At a fast listener's speed the sentence lasts little more than a second. Which hurts this listener more: stress on the wrong word, or a word dropped?"
  },
  {
   "id": "narrate",
   "name": "Long-form narration",
   "task": "Read a whole book or a long article in one steady voice.",
   "failure": "A name said two ways in one chapter, or a voice that drifts over an hour.",
   "criterion": "A blind test on whole paragraphs, not single sentences, and a count of the names it gets wrong from a list you write first.",
   "basis": "documented",
   "needs": {
    "offline": false,
    "keep": false,
    "nogpu": false,
    "wait": null,
    "space": null,
    "language": "en",
    "person": false,
    "fix": true,
    "sell": true
   },
   "next": "Run a blind test on a full page, and check 50 names from the book against the way their owners say them.",
   "link": "both",
   "ask": "A narrator must choose one of the seven readings from the story around the sentence. Over ten hours, which costs more: one wrong stress, or one name said two ways?"
  },
  {
   "id": "dub",
   "name": "Lecture in another language",
   "task": "Give a recorded lecture a spoken track in the students' language, here Hindi.",
   "failure": "Technical terms said wrongly, or speech sped up to fit the picture until nobody can follow it.",
   "criterion": "Scores from listeners who speak the language, for each language separately, and a list of the course's terms that must be said right.",
   "basis": "documented",
   "needs": {
    "offline": false,
    "keep": false,
    "nogpu": false,
    "wait": null,
    "space": null,
    "language": "hi",
    "person": false,
    "fix": true,
    "sell": false
   },
   "next": "Have speakers of the language judge ten sentences that carry the course's terms.",
   "link": "listen",
   "ask": "English marks the meaning of this sentence with stress. What carries that meaning in the students' language, and who can tell you whether the dub kept it?"
  },
  {
   "id": "agent",
   "name": "Phone support agent",
   "task": "Answer a caller in speech, soon enough that the call still feels like a conversation.",
   "failure": "A reply that starts so late that the caller speaks again, or a caller not told the voice is synthetic.",
   "criterion": "The wait before the first audio, at the number of callers you expect at once. The 400 ms budget borrows a telephone planning limit; using it for an agent is this page's guess.",
   "basis": "hypothesis",
   "needs": {
    "offline": false,
    "keep": false,
    "nogpu": false,
    "wait": 400,
    "space": null,
    "language": "en",
    "person": false,
    "fix": false,
    "sell": true
   },
   "next": "Time the wait at your busiest hour's number of callers; the calculator of Part 10 gives that number and the bill.",
   "link": "cost",
   "ask": "The caller hears the sentence after a wait. Which matters more on a phone line: the right stress, or a reply that starts inside the budget?"
  },
  {
   "id": "home",
   "name": "Offline home device",
   "task": "Speak short answers from a small computer in the house, with nothing sent out.",
   "failure": "A long silence before each answer, or a street name that a recording could never say.",
   "criterion": "Seconds of speech made per second of work, on the device itself. The one-second wait and the 500 MB store are this page's guesses.",
   "basis": "hypothesis",
   "needs": {
    "offline": true,
    "keep": true,
    "nogpu": true,
    "wait": 1000,
    "space": 500,
    "language": "en",
    "person": false,
    "fix": false,
    "sell": false
   },
   "next": "Time the first sentence on the device itself, from cold; a laptop's time says little about a small board.",
   "link": "cost",
   "ask": "The device must say the sentence with no help from a network. Which matters more here: that it starts within a second, or how it stresses the words?"
  },
  {
   "id": "asr",
   "name": "Test speech for a recogniser",
   "task": "Make spoken test cases for a speech recogniser from written sentences.",
   "failure": "The recogniser fails on the synthetic voice where it would have passed on a person: a false alarm.",
   "criterion": "The false-alarm rate against people reading the same sentences, and the word error rate on real speech that was held back.",
   "basis": "documented",
   "needs": {
    "offline": false,
    "keep": false,
    "nogpu": false,
    "wait": null,
    "space": null,
    "language": "en",
    "person": false,
    "fix": false,
    "sell": false
   },
   "next": "Record 20 of the sentences yourself and count the failures that happen only on the synthetic copy.",
   "link": "listen",
   "ask": "To a recogniser the seven readings are the same seven words. Which matters here: the stress, or a failure that only the synthetic voice causes?"
  }
 ]
};

// Written by hmspeak.listen.write_listendata(): do not edit by hand.
// Four texts spoken by two systems on this series' machine, and one control pair.
// Lengths and levels are measured on the stored files; `heard` is one recogniser's output.
export const LISTEN = {
 "made": "2026-12-24",
 "recogniser": "faster-whisper, model base.en",
 "systems": {
  "piper": {
   "name": "Piper",
   "detail": "a VITS model (Part 6), voice en_US-ljspeech-high, trained on LJ Speech"
  },
  "kokoro": {
   "name": "Kokoro-82M",
   "detail": "version 1.0 run with ONNX Runtime, voice af_heart"
  },
  "recording": {
   "name": "the recording",
   "detail": "LJ020-0104, read by Linda Johnson, as the file stores it"
  },
  "coarse": {
   "name": "the 6-bit copy",
   "detail": "the same recording with every sample rounded to 6 bits"
  }
 },
 "pairs": [
  {
   "id": "master",
   "kind": "systems",
   "text": "Master these, and do not let them master you.",
   "first": {
    "system": "piper",
    "file": "synth/piper-master-1.wav",
    "fs": 22050,
    "seconds": 2.635,
    "rms": 0.138118,
    "peak": 0.999969,
    "said": "mˈastə ðˈiːz, and duːnˌɒt lˈɛt ðˌɛm mˈastə juː.",
    "heard": "Master these and do not let them master you.",
    "errors": {
     "s": 0,
     "d": 0,
     "i": 0
    },
    "words": 9,
    "wer": 0.0
   },
   "second": {
    "system": "kokoro",
    "file": "synth/kokoro-master.wav",
    "fs": 24000,
    "seconds": 2.56,
    "rms": 0.077463,
    "peak": 0.486389,
    "said": "mˈæstɚ ðˈiːz, ænd duːnˌɑːt lˈɛt ðˌɛm mˈæstɚ juː.",
    "heard": "Master these and do not let them master you.",
    "errors": {
     "s": 0,
     "d": 0,
     "i": 0
    },
    "words": 9,
    "wer": 0.0
   }
  },
  {
   "id": "money",
   "kind": "systems",
   "text": "I didn't say she stole the money.",
   "first": {
    "system": "piper",
    "file": "synth/piper-money-1.wav",
    "fs": 22050,
    "seconds": 1.753,
    "rms": 0.147674,
    "peak": 0.999969,
    "said": "aɪ dˈɪdnt sˈeɪ ʃiː stˈəʊl ðə mˈʌni.",
    "heard": "I didn't say she stole the money.",
    "errors": {
     "s": 0,
     "d": 0,
     "i": 0
    },
    "words": 7,
    "wer": 0.0
   },
   "second": {
    "system": "kokoro",
    "file": "synth/kokoro-money.wav",
    "fs": 24000,
    "seconds": 1.707,
    "rms": 0.073666,
    "peak": 0.864563,
    "said": "aɪ dˈɪdnt sˈeɪ ʃiː stˈoʊl ðə mˈʌni.",
    "heard": "I didn't say she stole the money.",
    "errors": {
     "s": 0,
     "d": 0,
     "i": 0
    },
    "words": 7,
    "wer": 0.0
   }
  },
  {
   "id": "read",
   "kind": "systems",
   "text": "I read it yesterday, and I read every day.",
   "first": {
    "system": "piper",
    "file": "synth/piper-read.wav",
    "fs": 22050,
    "seconds": 2.844,
    "rms": 0.151022,
    "peak": 0.999969,
    "said": "aɪ ɹˈiːd ɪt jˈɛstədˌeɪ, and aɪ ɹˈiːd ˈɛvɹɪ dˈeɪ.",
    "heard": "I read it yesterday and I read every day.",
    "errors": {
     "s": 0,
     "d": 0,
     "i": 0
    },
    "words": 9,
    "wer": 0.0
   },
   "second": {
    "system": "kokoro",
    "file": "synth/kokoro-read.wav",
    "fs": 24000,
    "seconds": 2.517,
    "rms": 0.075328,
    "peak": 0.56366,
    "said": "aɪ ɹˈiːd ɪt jˈɛstɚdˌeɪ, ænd aɪ ɹˈiːd ˈɛvɹi dˈeɪ.",
    "heard": "I read it yesterday, and I read every day.",
    "errors": {
     "s": 0,
     "d": 0,
     "i": 0
    },
    "words": 9,
    "wer": 0.0
   }
  },
  {
   "id": "price",
   "kind": "systems",
   "text": "Dr. Lee paid £3.50 at 10 St. James St.",
   "first": {
    "system": "piper",
    "file": "synth/piper-price.wav",
    "fs": 22050,
    "seconds": 4.319,
    "rms": 0.135469,
    "peak": 0.999969,
    "said": "dˈɒktə.lˈiː pˈeɪd pˈaʊnd θɹˈiː pɔɪnt fˈaɪv zˈiəɹəʊ at tˈɛn sənt.dʒˈeɪmz sənt.",
    "heard": "Dr. Lee paid £3 .50 at Tencent, Jamescent.",
    "errors": {
     "s": 2,
     "d": 2,
     "i": 0
    },
    "words": 10,
    "wer": 0.4
   },
   "second": {
    "system": "kokoro",
    "file": "synth/kokoro-price.wav",
    "fs": 24000,
    "seconds": 4.181,
    "rms": 0.07503,
    "peak": 0.561493,
    "said": "dˈɑːktɚ. lˈiː pˈeɪd pˈaʊnd θɹˈiː pɔɪnt fˈaɪv zˈiəɹoʊ æt tˈɛn sənt. dʒˈeɪmz sənt.",
    "heard": "Dr. Lee paid £3 .50 at 10, St. James sent.",
    "errors": {
     "s": 1,
     "d": 0,
     "i": 0
    },
    "words": 10,
    "wer": 0.1
   }
  },
  {
   "id": "control",
   "kind": "control",
   "text": "Master these, and do not let them master you.",
   "first": {
    "system": "recording",
    "file": "LJ020-0104.wav",
    "fs": 22050,
    "seconds": 3.153,
    "rms": 0.068326,
    "peak": 0.617157,
    "said": "",
    "heard": "Master these, and do not let them master you.",
    "errors": {
     "s": 0,
     "d": 0,
     "i": 0
    },
    "words": 9,
    "wer": 0.0
   },
   "second": {
    "system": "coarse",
    "file": "LJ020-0104.wav",
    "fs": 22050,
    "seconds": 3.153,
    "rms": 0.068751,
    "peak": 0.625,
    "said": "",
    "heard": "",
    "errors": {
     "s": 0,
     "d": 0,
     "i": 0
    },
    "words": 9,
    "wer": 0.0,
    "bits": 6,
    "snrDb": 18.36
   }
  }
 ]
};

export type LessonId = 'slip' | 'cast' | 'knit' | 'off' | 'purl';

export interface Move {
  /** Name of the animation. */
  key: string;
  /** Name of the lettering, when it differs from the animation. */
  word?: string;
  /** Label under the pearl. */
  label: string;
  how: string;
}

export interface CheckOption {
  label: string;
  heading: string;
  tip: string;
  /** Which animation strip to show beside the learner's own knitting. */
  strip: string;
  ok: boolean;
}

export interface Lesson {
  id: LessonId;
  name: string;
  moves: Move[];
  /** The last move only happens once, on the very last stitch. */
  ending?: boolean;
  /** How many the learner makes with real yarn. */
  goal: number;
  /** Rows take turns between this lesson and its own moves, starting with this one. */
  turnsWith?: LessonId;
  /** Needs a needle full of new stitches first. */
  freshNeedle?: boolean;
  /** Lesson to offer after this one, when it isn't simply the next in the list. */
  then?: LessonId;
  /** Already there before they begin: the slip knot is the first cast-on stitch. */
  start: number;
  one: string;
  many: string;
  doneButton: string;
  check: CheckOption[];
  yayTitle: string;
  yayLine: string;
}

export const LESSONS: Lesson[] = [
  {
    id: 'slip',
    name: 'Slip knot',
    moves: [
      { key: 'loop', label: 'Loop', how: 'Make a loop, ball yarn on top.' },
      { key: 'tuck', label: 'Tuck', how: 'Tuck the ball yarn behind the loop.' },
      { key: 'pull', label: 'Pull', how: 'Pull that yarn up through the loop.' },
      { key: 'snug', label: 'Snug', how: 'Hold the new loop and tug both ends.' },
      { key: 'slide', label: 'Slide', how: 'Slide the needle in and snug it up.' },
    ],
    goal: 1,
    start: 0,
    one: 'knot',
    many: 'knots',
    doneButton: 'I tied one',
    check: [
      { label: 'It slides', heading: 'Perfect, that’s the one', tip: 'Tug the ball yarn and the loop shrinks. That’s how you know it’s a slip knot.', strip: 'slide', ok: true },
      { label: 'It’s stuck', heading: 'That’s a regular knot', tip: 'The whole end went through. Undo it, and pull just a bend of yarn through the loop.', strip: 'pull', ok: false },
      { label: 'It fell apart', heading: 'The yarn missed the loop', tip: 'Tuck the ball yarn behind the loop first, then pull it up through the middle.', strip: 'tuck', ok: false },
    ],
    yayTitle: 'slip_yay',
    yayLine: 'Every bit of knitting starts with this.',
  },
  {
    id: 'cast',
    name: 'Casting on',
    moves: [
      { key: 'twist', label: 'Twist', how: 'Twist the ball yarn into a loop.' },
      { key: 'slip', label: 'Slip', how: 'Slip the loop over the needle tip.' },
      { key: 'hug', label: 'Snug', how: 'Pull gently until it hugs the needle.' },
    ],
    goal: 12,
    start: 1,
    one: 'stitch',
    many: 'stitches',
    doneButton: 'I made one',
    check: [
      { label: 'All snug', heading: 'Lovely and even', tip: 'Twelve loops that slide along the needle. The slip knot counts as the first one.', strip: 'hug', ok: true },
      { label: 'Too tight', heading: 'Let them breathe', tip: 'If they won’t slide, you’ll struggle to knit them. Take them off and pull less.', strip: 'slip', ok: false },
      { label: 'It unwinds', heading: 'That loop needs a twist', tip: 'The yarn has to cross itself. Twist the loop once before you slip it on.', strip: 'twist', ok: false },
    ],
    yayTitle: 'cast_yay',
    yayLine: 'Your needle is full and ready to knit.',
  },
  {
    id: 'knit',
    name: 'Knit stitch',
    moves: [
      { key: 'in', label: 'In', how: 'Needle in, front to back.' },
      { key: 'around', label: 'Around', how: 'Wrap the yarn once around the back.' },
      { key: 'through', label: 'Through', how: 'Pull the new loop towards you.' },
      { key: 'off', label: 'Off', how: 'Let the old stitch slide away.' },
    ],
    goal: 8,
    start: 0,
    one: 'row',
    many: 'rows',
    doneButton: 'I finished a row',
    check: [
      { label: 'Bumpy ridges', heading: 'Perfect, that’s the look', tip: 'Knitting every row makes bumpy ridges. Wobbly edges are normal too.', strip: 'ridges', ok: true },
      { label: 'It has a hole', heading: 'An extra loop snuck in', tip: 'Count your stitches. One too many? Knit two together once. The hole can stay.', strip: 'hole', ok: false },
      { label: 'It got wider', heading: 'A few extra stitches', tip: 'Knit two together for each extra one. Starting a row, keep the yarn down, not over the needle.', strip: 'wide', ok: false },
    ],
    yayTitle: 'yay',
    yayLine: 'Eight real rows, and Pip is so proud.',
  },
  {
    id: 'off',
    name: 'Casting off',
    moves: [
      { key: 'knit', label: 'Knit', how: 'Knit until two are on the right needle.' },
      { key: 'lift', label: 'Lift', how: 'Left needle into the first one you knitted.' },
      { key: 'over', label: 'Over', how: 'Lift it over its neighbour and let go.' },
      { key: 'finish', label: 'Finish', how: 'One left? Cut a long tail and pull it through.' },
    ],
    ending: true,
    goal: 12,
    start: 0,
    one: 'stitch',
    many: 'stitches',
    doneButton: 'One’s off',
    check: [
      { label: 'Flat and neat', heading: 'It’s really finished', tip: 'A little chain runs along the top. Thread the loose ends through a few bumps to hide them.', strip: 'edge', ok: true },
      { label: 'Puckered', heading: 'A bit too tight', tip: 'Give it a gentle stretch. Next time, knit this row looser, or use a bigger right needle.', strip: 'pucker', ok: false },
      { label: 'Unravelling', heading: 'Catch that last loop', tip: 'Pick the loop up with your needle, then pull the cut end all the way through it.', strip: 'finish', ok: false },
    ],
    yayTitle: 'off_yay',
    yayLine: 'Off the needles, and all your own work.',
  },
  {
    id: 'purl',
    name: 'Purl stitch',
    moves: [
      { key: 'purl_in', word: 'in', label: 'In', how: 'Yarn in front. Needle in, right to left.' },
      { key: 'purl_around', word: 'around', label: 'Around', how: 'Wrap the yarn over the top and back under.' },
      { key: 'purl_back', word: 'back', label: 'Back', how: 'Push the new loop away, out the back.' },
      { key: 'purl_off', word: 'off', label: 'Off', how: 'Let the old stitch slide away.' },
    ],
    turnsWith: 'knit',
    freshNeedle: true,
    then: 'off',
    goal: 8,
    start: 0,
    one: 'row',
    many: 'rows',
    doneButton: 'I finished a row',
    check: [
      { label: 'Smooth Vs', heading: 'Perfect, smooth as satin', tip: 'Little Vs on the front, bumps on the back. The edges love to curl, and that’s normal.', strip: 'smooth', ok: true },
      { label: 'Bumpy line', heading: 'Two rows matched', tip: 'Check the side facing you before each row. See Vs? Knit. See bumps? Purl.', strip: 'bump', ok: false },
      { label: 'Extra loops', heading: 'The yarn was behind', tip: 'Bring it to the front before every purl, or it hops over the needle and adds a loop.', strip: 'purl_in', ok: false },
    ],
    yayTitle: 'purl_yay',
    yayLine: 'Knit and purl. That’s all knitting is.',
  },
];

/** The moves for the row they are on. `row` counts from 1. */
export function rowMoves(l: Lesson, row: number): { name: string; moves: Move[] } {
  const other = l.turnsWith && row % 2 === 1 ? LESSONS.find((x) => x.id === l.turnsWith) : undefined;
  return { name: (other ?? l).id, moves: (other ?? l).moves };
}

/** Shown in the lesson list, but not teachable yet. */
export const LATER = ['Ribbing', 'Stripes', 'Making it wider'];

export const lessonById = (id: LessonId): Lesson => LESSONS.find((l) => l.id === id)!;

/* What Python would answer, for the demo page. Invented data only.
   Every action of backend/actions.py needs its answer here. tests/test_demo.py asks both the same questions. */
const IDEAS = [
  { id: 1, name: 'Read the news in two minutes', audience: 'busy parents' },
  { id: 2, name: 'Learn ten Spanish words a day', audience: 'travellers' },
  { id: 3, name: 'Plan the meals of a week', audience: 'families' },
];
const ANSWERS = {
  ideas: ({ word = '' }) => ({ ideas: IDEAS.filter(idea => `${idea.name} ${idea.audience}`.toLowerCase().includes(word.trim().toLowerCase())) }),
  add({ name = '', audience = '' }) {
    if (!name.trim()) return { error: 'Please write down the idea. A few words are enough.' };
    IDEAS.unshift({ id: Math.max(0, ...IDEAS.map(idea => idea.id)) + 1, name: name.trim(), audience: audience.trim() || 'everyone' });
    return { saved: true };
  },
  remove({ id }) {
    const place = IDEAS.findIndex(idea => idea.id === id);
    if (place < 0) return { error: 'This idea is already gone.' };
    IDEAS.splice(place, 1);
    return { removed: true };
  },
  slow_job: () => new Promise(done => setTimeout(() => done({ text: `${IDEAS.length} ideas checked` }), 2500)),
};
// a copy, because the real server also sends copies
const answer = async ({ action, ...data }) => structuredClone(await ANSWERS[action](data));

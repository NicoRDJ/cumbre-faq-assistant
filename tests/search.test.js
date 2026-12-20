const test = require('node:test');
const assert = require('node:assert');
const { createIndex, answer } = require('../search.js');
const search = createIndex(require('../faq.json'));

const cases = [
  ['What time do you open on weekends?', 'hours'],
  ['how much is a monthly membership', 'prices'],
  ['I have never climbed before', 'beginners'],
  ['Can I rent shoes?', 'gear'],
  ['can my daughter climb', 'kids'],
  ['I want to cancel', 'freeze'],
  ['is there parking', 'where'],
  ['birthday party for my team', 'groups'],
];
for (const [question, id] of cases) {
  test(question, () => assert.strictEqual(answer(search, question).doc?.id, id));
}

test('hands over when the question is off topic', () => {
  assert.strictEqual(answer(search, 'Do you sell car insurance?').type, 'handoff');
  assert.strictEqual(answer(search, '').type, 'handoff');
});

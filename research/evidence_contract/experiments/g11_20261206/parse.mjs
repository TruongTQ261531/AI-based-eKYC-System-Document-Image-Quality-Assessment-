import { readFileSync } from 'node:fs';
import { pathToFileURL } from 'node:url';

const { parse } = await import(pathToFileURL(process.argv[2]));
const entries = Object.entries(JSON.parse(readFileSync(0, 'utf8')));
const pairs = entries.map(([id, literal]) => {
  // Generator guarantees a two-line TD3 shape. The only malformed character is a changed check digit.
  const result = parse(literal, { autocorrect: false });
  return [id, { format: result.format, valid: result.valid, fields: result.fields }];
});
process.stdout.write(JSON.stringify(Object.fromEntries(pairs)));

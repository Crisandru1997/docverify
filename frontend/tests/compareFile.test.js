import { test } from 'node:test';
import assert from 'node:assert/strict';
import * as fc from 'fast-check';
import { fileError } from '../src/compareFile.js';

const limit = 20 * 1024 ** 2;
const suffix = fc.constantFrom('PDF', 'docX', 'doc', 'jpg', 'jpeg', 'png', 'TifF', 'tif');
test('accept supported suffixes through the exact size limit', () => {
  fc.assert(fc.property(fc.string(), suffix, fc.integer({min: 1, max: limit}),
    (stem, format, size) => {
      const name = stem + '.' + format;
      assert.equal(fileError({name, size}), null);
      assert.equal(fileError({name, size: limit}), null);
    }), {numRuns: 500});
});
test('reject oversize files and unsupported final suffixes', () => {
  fc.assert(fc.property(fc.string(), suffix, fc.integer({min: limit + 1}),
    (stem, format, size) => {
      const name = stem + '.' + format;
      assert.equal(fileError({name, size}), 'Supera el límite de 20 MB');
      assert.equal(fileError({name: name + '.txt', size: 1}), 'Formato no soportado');
    }), {numRuns: 500});
});

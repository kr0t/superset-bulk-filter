/**
 * Licensed to the Apache Software Foundation (ASF) under one
 * or more contributor license agreements.  See the NOTICE file
 * distributed with this work for additional information
 * regarding copyright ownership.  The ASF licenses this file
 * to you under the Apache License, Version 2.0 (the
 * "License"); you may not use this file except in compliance
 * with the License.  You may obtain a copy of the License at
 *
 *   http://www.apache.org/licenses/LICENSE-2.0
 *
 * Unless required by applicable law or agreed to in writing,
 * software distributed under the License is distributed on an
 * "AS IS" BASIS, WITHOUT WARRANTIES OR CONDITIONS OF ANY
 * KIND, either express or implied.  See the License for the
 * specific language governing permissions and limitations
 * under the License.
 */
import { mergeBulkValues, parseBulkValues } from './bulkValues';

test('preserves identifiers, internal spaces, punctuation and removes duplicates', () => {
  expect(
    parseBulkValues(' 00123\r\n\n00123\n+7000\nИванов Иван\na,b', 'text'),
  ).toEqual({
    count: 5,
    values: ['00123', '+7000', 'Иванов Иван', 'a,b'],
  });
});
test('validates the final selection without silently truncating', () => {
  const hundred = Array.from({ length: 100 }, (_, i) => String(i));
  expect(mergeBulkValues(hundred, ['old'], false)).toHaveLength(100);
  expect(mergeBulkValues(['0'], hundred, true)).toHaveLength(100);
  expect(() => mergeBulkValues(['new'], hundred, true)).toThrow('100');
  expect(() => mergeBulkValues([], [], false)).toThrow();
});
test('converts typed values and rejects invalid or lossy inputs', () => {
  expect(parseBulkValues('01\n1\n2.5', 'number').values).toEqual([1, 2.5]);
  expect(parseBulkValues('true\n0\nFALSE', 'boolean').values).toEqual([
    true,
    false,
  ]);
  expect(parseBulkValues('1980-01-15', 'date').values).toEqual([
    Date.UTC(1980, 0, 15),
  ]);
  expect(() => parseBulkValues('2025-02-30', 'date')).toThrow();
  expect(() => parseBulkValues('9007199254740993', 'number')).toThrow();
  expect(() => parseBulkValues('1,2', 'number')).toThrow();
  expect(() => parseBulkValues('a\tb', 'text')).toThrow();
});

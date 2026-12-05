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
/** Parse a pasted column without losing the representation of text identifiers. */
export type BulkValue = string | number | boolean | null;
export type BulkKind = 'text' | 'number' | 'boolean' | 'date';
export const BULK_LIMIT = 100;

export function parseBulkValues(text: string, kind: BulkKind) {
  const lines = text
    .split(/\r?\n/)
    .map(line => line.trim())
    .filter(Boolean);
  const values: BulkValue[] = lines.map((line, index) => {
    if (line.includes('\t')) {
      throw new Error(`Строка ${index + 1}: вставьте только один столбец.`);
    }
    if (kind === 'number') {
      if (!/^[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?$/.test(line)) {
        throw new Error(`Строка ${index + 1}: требуется число с точкой.`);
      }
      const value = Number(line);
      if (
        !Number.isFinite(value) ||
        (Number.isInteger(value) && !Number.isSafeInteger(value))
      ) {
        throw new Error(
          `Строка ${index + 1}: число выходит за точный диапазон.`,
        );
      }
      return value;
    }
    if (kind === 'boolean') {
      if (/^(true|1)$/i.test(line)) return true;
      if (/^(false|0)$/i.test(line)) return false;
      throw new Error(`Строка ${index + 1}: используйте true/false или 1/0.`);
    }
    if (kind === 'date') {
      // Match the epoch-millisecond values returned for temporal select columns.
      if (!/^\d{4}-\d{2}-\d{2}$/.test(line)) {
        throw new Error(`Строка ${index + 1}: используйте дату YYYY-MM-DD.`);
      }
      const value = Date.parse(`${line}T00:00:00Z`);
      if (
        !Number.isFinite(value) ||
        new Date(value).toISOString().slice(0, 10) !== line
      ) {
        throw new Error(`Строка ${index + 1}: неверная дата.`);
      }
      return value;
    }
    return line;
  });
  return { values: [...new Set(values)], count: lines.length };
}

/** Apply the limit to the final selection, including previously selected values. */
export function mergeBulkValues(
  incoming: BulkValue[],
  current: BulkValue[],
  append: boolean,
) {
  const values = [...new Set([...(append ? current : []), ...incoming])];
  if (!incoming.length) throw new Error('Вставьте хотя бы одно значение.');
  if (values.length > BULK_LIMIT) {
    throw new Error(
      `Максимум ${BULK_LIMIT} уникальных значений в итоговом выборе.`,
    );
  }
  return values;
}

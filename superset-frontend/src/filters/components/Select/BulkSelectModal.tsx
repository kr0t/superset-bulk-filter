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
import { useState } from 'react';
import { t } from '@superset-ui/core';
import { Button, Input, Modal } from '@superset-ui/core/components';
import {
  BulkKind,
  BulkValue,
  mergeBulkValues,
  parseBulkValues,
} from './bulkValues';

/** Local editor; selection changes only after confirmation through the normal filter hook. */
export default function BulkSelectModal({
  current,
  kind,
  disabled,
  onApply,
}: {
  current: BulkValue[];
  kind: BulkKind;
  disabled: boolean;
  onApply: (values: BulkValue[]) => void;
}) {
  const [show, setShow] = useState(false);
  const [text, setText] = useState('');
  const [append, setAppend] = useState(false);
  let values: BulkValue[] = [];
  let count = 0;
  let unique = 0;
  let error = '';
  try {
    const parsed = parseBulkValues(text, kind);
    count = parsed.count;
    unique = parsed.values.length;
    values = mergeBulkValues(parsed.values, current, append);
  } catch (reason) {
    error = reason instanceof Error ? reason.message : String(reason);
  }
  return (
    <>
      <Button
        buttonSize="small"
        disabled={disabled}
        onClick={() => {
          setText('');
          setAppend(false);
          setShow(true);
        }}
      >
        {t('Вставить список')}
      </Button>
      <Modal
        show={show}
        title={t('Вставить список значений')}
        onHide={() => setShow(false)}
        primaryButtonName={t('Готово')}
        disablePrimaryButton={Boolean(error) || disabled}
        onHandledPrimaryAction={() => {
          if (error || disabled) return;
          onApply(values);
          setShow(false);
        }}
      >
        <p>
          {t(
            'Одно значение на строку. Не более 100 значений в итоговом выборе.',
          )}
        </p>
        <p>
          {kind === 'date'
            ? t('Формат даты: YYYY-MM-DD.')
            : kind === 'boolean'
              ? t('Логические значения: true/false или 1/0.')
              : kind === 'number'
                ? t('Десятичный разделитель — точка.')
                : t('Ведущие нули и внутренние пробелы сохраняются.')}
        </p>
        <Input.TextArea
          aria-label={t('Список значений')}
          rows={8}
          maxLength={100000}
          value={text}
          onChange={event => setText(event.target.value)}
        />
        <label>
          <input
            type="checkbox"
            checked={append}
            onChange={event => setAppend(event.target.checked)}
          />{' '}
          {t('Добавить к выбранным (иначе заменить)')}
        </label>
        <p aria-live="polite">
          {t(
            'Строк: %s; уникальных: %s; итоговый выбор: %s',
            count,
            unique,
            values.length,
          )}
        </p>
        {text && error && <p role="alert">{error}</p>}
        <p>
          {t(
            'После вставки примените фильтры дашборда. Остальные фильтры продолжают действовать.',
          )}
        </p>
      </Modal>
    </>
  );
}

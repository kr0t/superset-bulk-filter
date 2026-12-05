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
import { fireEvent, render, screen } from 'spec/helpers/testing-library';
import BulkSelectModal from './BulkSelectModal';

test('confirms values outside loaded options and preserves leading zeros', () => {
  const onApply = jest.fn();
  render(
    <BulkSelectModal
      current={['old']}
      kind="text"
      disabled={false}
      onApply={onApply}
    />,
  );
  fireEvent.click(screen.getByRole('button', { name: 'Вставить список' }));
  fireEvent.change(screen.getByRole('textbox', { name: 'Список значений' }), {
    target: { value: '00123\n00123\n00456' },
  });
  expect(onApply).not.toHaveBeenCalled();
  fireEvent.click(screen.getByRole('button', { name: 'Готово' }));
  expect(onApply).toHaveBeenCalledWith(['00123', '00456']);
});
test('append uses existing selection and disables confirmation above limit', () => {
  const onApply = jest.fn();
  render(
    <BulkSelectModal
      current={Array.from({ length: 100 }, (_, i) => String(i))}
      kind="text"
      disabled={false}
      onApply={onApply}
    />,
  );
  fireEvent.click(screen.getByRole('button', { name: 'Вставить список' }));
  fireEvent.change(screen.getByRole('textbox', { name: 'Список значений' }), {
    target: { value: 'new' },
  });
  fireEvent.click(screen.getByRole('checkbox'));
  expect(screen.getByRole('alert')).toHaveTextContent('100');
  expect(screen.getByRole('button', { name: 'Готово' })).toBeDisabled();
  expect(onApply).not.toHaveBeenCalled();
});

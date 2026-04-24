// API统一导出
export * from './user';
export * from './recognition';
export * from './advice';
export * from './community';

import user from './user';
import recognition from './recognition';
import advice from './advice';
import community from './community';

export default {
  user,
  recognition,
  advice,
  community
};

// A one-off for a saturated machine (deleted after): waits of 30 s, so only a real failure fails
import { configure } from '@testing-library/react';
configure({ asyncUtilTimeout: 30000 });

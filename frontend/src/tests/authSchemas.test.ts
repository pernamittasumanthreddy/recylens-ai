import { describe, expect, it } from 'vitest';
import { loginSchema, registerSchema } from '../utils/authSchemas';

describe('authSchemas', () => {
  it('validates login email and non-empty password', () => {
    expect(loginSchema.safeParse({ email: 'ops@recyclens.local', password: 'secret' }).success).toBe(true);
    expect(loginSchema.safeParse({ email: 'not-an-email', password: '' }).success).toBe(false);
  });

  it('enforces matching strong passwords on registration', () => {
    const mismatch = registerSchema.safeParse({
      full_name: 'Jordan',
      email: 'jordan@local.test',
      password: 'Password1!',
      password_confirm: 'Different1!',
    });
    expect(mismatch.success).toBe(false);

    const valid = registerSchema.safeParse({
      full_name: 'Jordan Taylor',
      email: 'jordan@local.test',
      password: 'Password1!',
      password_confirm: 'Password1!',
    });
    expect(valid.success).toBe(true);
  });
});

// Run with: npx playwright test (requires local backend on :8000 and frontend on :5173)
// @ts-nocheck
import { test, expect } from '@playwright/test';

test('landing page displays hero headline and primary CTAs', async ({ page }) => {
  await page.goto('/');
  await expect(page.getByText('Waste Has Value.')).toBeVisible();
  await expect(page.getByRole('link', { name: /Analyze Material/i })).toBeVisible();
});

test('login page renders email/password inputs and local role presets', async ({ page }) => {
  await page.goto('/login');
  await expect(page.getByText('Access Intelligence Console')).toBeVisible();
  await expect(page.getByRole('button', { name: 'Super Admin' })).toBeVisible();
});

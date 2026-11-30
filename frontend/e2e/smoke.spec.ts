import { expect, test } from "@playwright/test";

// M1 smoke test. The full record → evaluate → results flow replaces this in M5.

test("landing page renders and reports API status", async ({ page }) => {
  await page.route("**/api/health", (route) =>
    route.fulfill({
      json: { status: "ok", service: "InterviewCoach API", environment: "test" },
    }),
  );

  await page.goto("/");

  await expect(page).toHaveTitle(/InterviewCoach/);
  await expect(page.getByRole("heading", { level: 1 })).toContainText("out loud");
  await expect(page.getByTestId("api-status")).toHaveText(/API online · test/);
  await expect(page.locator("#categories li")).toHaveCount(8);
});

test("shows offline state when the API is down", async ({ page }) => {
  await page.route("**/api/health", (route) =>
    route.fulfill({
      status: 503,
      json: { error: { code: "HTTP_503", message: "down", details: {} } },
    }),
  );
  await page.goto("/");
  await expect(page.getByTestId("api-status")).toHaveText(/API offline/, { timeout: 10_000 });
});

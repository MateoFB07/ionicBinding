import { expect, test } from '@playwright/test';

async function selectPriority(page: import('@playwright/test').Page, name: string) {
  await page.locator('.filter-select').click();
  const popover = page.locator('ion-popover').last();
  await expect(popover).toBeVisible();
  await popover.getByRole('radio', { name }).click();
  await expect(popover).toBeHidden();
}

test.describe('TrackingSpace: flujo completo del operario', () => {
  test('carga, busca, filtra, cambia el estado, alterna el tema y sin errores de consola', async ({ page }) => {
    const errores: string[] = [];
    page.on('console', (msg) => {
      if (msg.type() === 'error') errores.push(msg.text());
    });
    page.on('pageerror', (error) => errores.push(error.message));

    await page.goto('/');
    await expect(page).toHaveURL(/\/home$/);
    await expect(page.locator('ion-title')).toContainText('TrackingSpace');
    await expect(page.locator('app-package-card')).toHaveCount(6);
    await expect(page.locator('.list-heading span')).toHaveText('6 paquetes');

    // Búsqueda por código de seguimiento y por hub de destino.
    const search = page.locator('ion-searchbar input');
    await search.fill('LTK-4032');
    await expect(page.locator('app-package-card')).toHaveCount(1);
    await expect(page.getByText('LTK-4032-ES')).toBeVisible();
    await search.fill('HUB-MAD');
    await expect(page.locator('app-package-card')).toHaveCount(2);

    // Filtro por prioridad y combinación de ambos criterios.
    await search.fill('');
    await selectPriority(page, 'Critical');
    await expect(page.locator('app-package-card')).toHaveCount(2);
    await expect(page.locator('app-package-card .priority-critical')).toHaveCount(2);
    await search.fill('NO-EXISTE');
    await expect(page.getByText('No se encontraron paquetes')).toBeVisible();

    // Cambio de estado desde el componente hijo hacia el servicio.
    await selectPriority(page, 'Todas');
    await search.fill('');
    const primera = page.locator('app-package-card').first();
    await expect(primera.locator('.status-pill')).toHaveText('EN TRÁNSITO');
    await primera.locator('.btn-approve').click();
    await expect(primera.locator('.status-pill')).toHaveText('INSPECCIONADO');
    await primera.locator('.btn-reject').click();
    await expect(primera.locator('.status-pill')).toHaveText('RECHAZADO');

    // Tema persistente y nombres accesibles.
    await expect(page.locator('html')).toHaveClass(/dark/);
    await page.locator('.theme-toggle').click();
    await expect(page.locator('html')).not.toHaveClass(/dark/);
    await page.reload();
    await expect(page.locator('html')).not.toHaveClass(/dark/);
    await expect(page.locator('ion-searchbar')).toHaveAttribute('aria-label', /Buscar paquetes/);
    await expect(page.getByRole('button', { name: /modo/ })).toBeVisible();

    expect(errores, `errores de consola: ${errores.join(' | ')}`).toEqual([]);
  });
});

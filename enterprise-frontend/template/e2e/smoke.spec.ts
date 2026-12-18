import { expect, type Page, test } from '@playwright/test';

// e2e 冒烟六条：登录回跳 / 列表渲染 / 新建提交 / 按钮级权限 / 无权深链 403 /
// 暗色偏好持久化。数据全走 umi mock（dev server），无外部依赖。
// 账号见 mock/auth.ts：admin/admin123（含 projects:manage）、viewer/viewer123（只读）。
//
// dev server 冷启动首次打包可到 1–2 分钟（页面会先渲染 "Bundling…"）。webServer
// 的 url 就绪只代表 HTTP 可达，不代表 bundle 完成；因此等待登录表单可见再跑用例，
// 与 visual.spec 的「目标元素可见 + networkidle」就绪判据一致。
test.describe.configure({ timeout: 300_000 });

async function login(page: Page, username: string, password: string) {
  await page.goto('/?login=1');
  await page
    .getByLabel('用户名')
    .waitFor({ state: 'visible', timeout: 180_000 });
  await page.getByLabel('用户名').fill(username);
  await page.getByLabel('密码').fill(password);
  await page.getByRole('button', { name: /^登\s?录$/ }).click();
  // 登录成功整页跳转回首页
  await page.waitForURL((url) => !url.searchParams.has('login'));
}

async function openProjects(page: Page) {
  await page.getByRole('link', { name: '项目管理' }).click();
  await page.waitForURL('**/projects');
}

test.beforeEach(async ({ page, request }) => {
  // 用例隔离：mock 内存态在 dev server 上跨用例/spec 持久；每条冒烟用例前
  // 恢复到 seed，避免「新建项目」插入的动态行泄漏给后续用例（含视觉采集）。
  const reset = await request.post('/api/__mock/reset/projects', {
    timeout: 180_000,
  });
  expect(reset.ok()).toBe(true);
  // 未登录访问任何页面都会被 401 收敛到 /?login=1，直接从登录页起步避免导航打断
  await page.goto('/?login=1');
  await page.evaluate(() => {
    localStorage.removeItem('token');
    localStorage.removeItem('my-admin.settings');
  });
  // 冷启动打包完成前不进入用例；180s 覆盖首包最坏时长，测试总超时见上方 configure。
  await page
    .getByLabel('用户名')
    .waitFor({ state: 'visible', timeout: 180_000 });
});

test('admin 登录后可见项目管理菜单并进入列表', async ({ page }) => {
  await login(page, 'admin', 'admin123');
  await expect(page.getByRole('link', { name: '项目管理' })).toBeVisible();
  await openProjects(page);
  // mock 示例数据首行可见（分页默认 10 条）
  await expect(
    page.getByRole('cell', { name: '长三角水体遥感监测' }),
  ).toBeVisible();
});

test('新建项目提交后列表出现新行', async ({ page }) => {
  await login(page, 'admin', 'admin123');
  await openProjects(page);
  // mock 数据是 dev server 内存态、跨用例累积，用唯一名称避免歧义
  const name = `e2e 冒烟新建项目 ${Date.now()}`;
  await page.getByRole('button', { name: /新建项目/ }).click();
  const dialog = page.getByRole('dialog');
  await dialog.getByLabel('项目名称').fill(name);
  await dialog.getByLabel('负责人').fill('陈屿');
  await dialog.getByRole('button', { name: /^保\s?存$/ }).click();
  await expect(page.getByRole('cell', { name })).toBeVisible({
    timeout: 10_000,
  });
});

test('viewer 直接从名称查看详情，不显示写操作区', async ({ page }) => {
  await login(page, 'viewer', 'viewer123');
  await openProjects(page);
  const name = '长三角水体遥感监测';
  const project = page.getByRole('button', { name });
  await expect(project).toBeVisible();
  await expect(page.getByRole('button', { name: /新建项目/ })).toHaveCount(0);
  await expect(page.getByRole('columnheader', { name: '操作' })).toHaveCount(0);
  await project.click();
  const detail = page.getByRole('dialog', { name: '项目详情' });
  await expect(detail.getByText(name, { exact: true })).toBeVisible();
});

test('未登录深链 /projects 被 401 收敛到登录弹层并带回跳', async ({ page }) => {
  await page.goto('/projects');
  await page.waitForURL(
    (url) => url.pathname === '/' && url.searchParams.has('login'),
    { timeout: 10_000 },
  );
  const dialog = page.getByRole('dialog');
  await expect(dialog).toBeVisible();
  expect(new URL(page.url()).searchParams.get('redirect')).toBe('/projects');
  await dialog.getByLabel('用户名').fill('admin');
  await dialog.getByLabel('密码').fill('admin123');
  await dialog.getByRole('button', { name: /^登\s?录$/ }).click();
  await expect(page).toHaveURL(/\/projects$/);
  await expect(
    page.getByRole('cell', { name: '长三角水体遥感监测' }),
  ).toBeVisible();
});

test('暗色偏好经导航区开关持久化，刷新后仍生效', async ({ page }) => {
  await login(page, 'admin', 'admin123');
  const toggle = page.getByRole('button', { name: '暗色模式' });
  await toggle.focus();
  await page.keyboard.press('Enter');
  await expect(toggle).toHaveAttribute('aria-pressed', 'true');
  const stored = await page.evaluate(() =>
    JSON.parse(localStorage.getItem('my-admin.settings') ?? 'null'),
  );
  // 只存主题：布局参数不进用户偏好
  expect(stored).toEqual({ navTheme: 'realDark' });
  await page.reload();
  await expect(page.getByRole('link', { name: '项目管理' })).toBeVisible();
  await expect(page.getByRole('button', { name: '暗色模式' })).toHaveAttribute(
    'aria-pressed',
    'true',
  );
  await expect(
    page.locator('.ant-setting-drawer-handle, .ant-pro-setting-drawer-handle'),
  ).toHaveCount(0);
});

for (const viewport of [
  { width: 1280, height: 560 },
  { width: 992, height: 560 },
  ...(process.env.MOBILE === '1' ? [{ width: 390, height: 700 }] : []),
]) {
  test(`列表卡吃满内容区（${viewport.width}×${viewport.height}）：分页在首屏，表体滚动到末行`, async ({
    page,
  }) => {
    await page.setViewportSize(viewport);
    await login(page, 'admin', 'admin123');
    await page.goto('/projects');
    await expect(
      page.getByRole('cell', { name: '长三角水体遥感监测' }),
    ).toBeVisible();
    await expect(page.locator('.ant-table-body')).toHaveCSS(
      'scrollbar-width',
      'none',
    );
    const metrics = await page.evaluate(() => {
      const rect = (selector: string) =>
        document.querySelector(selector)?.getBoundingClientRect();
      const body = document.querySelector('.ant-table-body') as HTMLElement;
      const scrollable = body.scrollHeight > body.clientHeight;
      body.scrollTop = body.scrollHeight;
      body.scrollLeft = body.scrollWidth;
      const rows = body.querySelectorAll('tr.ant-table-row');
      const lastRow = rows[rows.length - 1].getBoundingClientRect();
      return {
        viewport: window.innerHeight,
        docScroll: document.documentElement.scrollHeight - window.innerHeight,
        card: rect('.page-card')?.bottom ?? 0,
        pagination: rect('.ant-pagination')?.bottom ?? 0,
        scrollable,
        lastColumnInside:
          lastRow.right <= body.getBoundingClientRect().right + 1,
        lastRowInside:
          lastRow.bottom <= body.getBoundingClientRect().bottom + 1,
        headerHeight: rect('.ant-table-header')?.height ?? 0,
        headerCellHeight: rect('.ant-table-thead th')?.height ?? 0,
      };
    });
    expect(metrics.docScroll).toBeLessThanOrEqual(0);
    // 卡底贴近视口底：只留内容区内边距，不扣不存在的 Header 高度
    expect(metrics.viewport - metrics.card).toBeLessThan(48);
    expect(metrics.pagination).toBeLessThanOrEqual(metrics.card);
    expect(metrics.pagination).toBeLessThanOrEqual(metrics.viewport);
    expect(metrics.scrollable).toBe(true);
    expect(metrics.lastRowInside).toBe(true);
    expect(metrics.lastColumnInside).toBe(true);
    // 固定表头保持完整高度，余高只由表体让出
    expect(metrics.headerHeight).toBeGreaterThanOrEqual(
      metrics.headerCellHeight - 1,
    );
  });
}

test('语言切换只用键盘完成，按钮名称与可见文字一致', async ({ page }) => {
  await login(page, 'admin', 'admin123');
  const language = page.getByRole('button', { name: '简体中文' });
  await expect(language).toHaveAttribute('aria-haspopup', 'menu');
  await language.focus();
  await page.keyboard.press('Enter');
  await expect(language).toHaveAttribute('aria-expanded', 'true');
  const english = page.getByRole('menuitem', { name: 'English' });
  const chinese = page.getByRole('menuitem', { name: '简体中文' });
  await expect(english).toBeFocused();
  await page.keyboard.press('ArrowDown');
  await expect(chinese).toBeFocused();
  await page.keyboard.press('ArrowUp');
  await expect(english).toBeFocused();
  await page.keyboard.press('Enter');
  await expect(page.getByRole('button', { name: 'Dark mode' })).toBeVisible();
  expect(await page.evaluate(() => localStorage.getItem('umi_locale'))).toBe(
    'en-US',
  );
});

test('flush 卡的非表格主内容（地图宿主）吃满卡体余高', async ({ page }) => {
  await login(page, 'admin', 'admin123');
  const sizes = await page.evaluate(() => {
    const host = document.createElement('div');
    host.innerHTML = `
      <div class="ant-card page-card page-card--flush" style="height:20rem">
        <div class="ant-card-body" style="padding:0;min-height:0;overflow:hidden">
          <div class="ant-alert" style="height:2rem">提示</div>
          <div class="ant-spin"><div class="ant-spin-container">
            <div data-map style="height:100%"></div>
          </div></div>
        </div>
      </div>`;
    document.body.appendChild(host);
    const height = (selector: string) =>
      host.querySelector(selector)?.getBoundingClientRect().height ?? 0;
    const result = {
      body: height('.ant-card-body'),
      alert: height('.ant-alert'),
      map: height('[data-map]'),
    };
    host.remove();
    return result;
  });
  expect(sizes.alert).toBeGreaterThan(0);
  expect(sizes.map).toBeGreaterThanOrEqual(sizes.body - sizes.alert - 1);
});

test('404 路由兜底页可达', async ({ page }) => {
  // 登录后再访问不存在路径（未登录会先被 401 收敛带走）
  await login(page, 'admin', 'admin123');
  await page.goto('/definitely-missing-page');
  await expect(page.getByText('404')).toBeVisible();
  await expect(page.getByText('页面不存在或已被移动。')).toBeVisible();
});

test('短视口下 404 页可滚动到返回首页', async ({ page }) => {
  await page.setViewportSize({ width: 1280, height: 400 });
  await login(page, 'admin', 'admin123');
  await page.goto('/definitely-missing-page');
  const back = page.getByRole('button', { name: /返回首页/ });
  await back.focus();
  await expect(back).toBeInViewport();
});

test.describe('全局滚动条样式', () => {
  const mobile = process.env.MOBILE === '1';
  test.use({
    viewport: { width: mobile ? 375 : 1280, height: 800 },
    hasTouch: mobile,
  });

  test('普通和强制颜色模式均隐藏滚动条并保留双轴操作', async ({
    page,
    context,
  }) => {
    await login(page, 'admin', 'admin123');
    await expect(page.getByRole('link', { name: '查看项目' })).toBeVisible();
    await page.evaluate(() => {
      const fixture = document.createElement('div');
      fixture.innerHTML = `
        <section aria-label="滚动测试区" tabindex="0"
          style="position:fixed;top:1rem;left:1rem;width:15rem;height:15rem;overflow:auto;z-index:9999">
          <div style="width:45rem;height:45rem">测试内容</div>
        </section>
        <div data-testid="virtual-scrollbar" class="ant-select-dropdown-list-scrollbar"></div>`;
      document.body.append(fixture);
    });
    const region = page.getByRole('region', { name: '滚动测试区' });
    const virtualScrollbar = page.getByTestId('virtual-scrollbar');
    await expect(region).toHaveCSS('scrollbar-width', 'none');
    await expect(virtualScrollbar).toHaveCSS('display', 'none');
    await region.hover();
    await expect(region).toHaveCSS('scrollbar-width', 'none');
    await expect(page.locator('html')).toHaveCSS('scrollbar-width', 'none');
    await page.mouse.wheel(120, 120);
    await expect
      .poll(() => region.evaluate((node) => node.scrollTop))
      .toBe(120);
    await expect
      .poll(() => region.evaluate((node) => node.scrollLeft))
      .toBe(120);

    await region.focus();
    await expect(region).toBeFocused();
    await page.keyboard.press('End');
    await expect
      .poll(() =>
        region.evaluate(
          (node) => node.scrollHeight - node.clientHeight - node.scrollTop,
        ),
      )
      .toBe(0);
    await page.keyboard.press('Home');
    await expect.poll(() => region.evaluate((node) => node.scrollTop)).toBe(0);
    await page.keyboard.press('ArrowRight');
    await expect
      .poll(() => region.evaluate((node) => node.scrollLeft))
      .toBeGreaterThan(120);

    if (mobile) {
      const session = await context.newCDPSession(page);
      await session.send('Input.synthesizeScrollGesture', {
        x: 150,
        y: 150,
        yDistance: -140,
        gestureSourceType: 'touch',
        preventFling: true,
      });
      await expect
        .poll(() => region.evaluate((node) => node.scrollTop))
        .toBeGreaterThan(0);
    }
    await page.emulateMedia({ forcedColors: 'active' });
    await expect(region).toHaveCSS('scrollbar-width', 'none');
    await expect(virtualScrollbar).toHaveCSS('display', 'none');
    await region.hover();
    await page.mouse.wheel(1000, 1000);
    await expect
      .poll(() =>
        region.evaluate((node) => [
          node.scrollWidth - node.clientWidth - node.scrollLeft,
          node.scrollHeight - node.clientHeight - node.scrollTop,
        ]),
      )
      .toEqual([0, 0]);
    await expect(region).toBeFocused();
  });
});

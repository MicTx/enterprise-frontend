import { readSettings, resetSettings, writeSettings } from './settings';

describe('主题偏好持久化', () => {
  beforeEach(() => {
    localStorage.clear();
  });

  it('无存储时返回亮色', () => {
    expect(readSettings()).toEqual({ navTheme: 'light' });
  });

  it('只持久化主题', () => {
    writeSettings({ navTheme: 'realDark' });
    expect(readSettings()).toEqual({ navTheme: 'realDark' });
    expect(JSON.parse(localStorage.getItem('my-admin.settings') ?? '')).toEqual(
      { navTheme: 'realDark' },
    );
  });

  it('兼容旧版整份布局设置：保留主题，忽略布局键', () => {
    localStorage.setItem(
      'my-admin.settings',
      JSON.stringify({ navTheme: 'realDark', layout: 'top', siderWidth: 320 }),
    );
    expect(readSettings()).toEqual({ navTheme: 'realDark' });
  });

  it('损坏数据回落默认值不抛错', () => {
    localStorage.setItem('my-admin.settings', '{broken json');
    expect(readSettings()).toEqual({ navTheme: 'light' });
    localStorage.setItem('my-admin.settings', 'null');
    expect(readSettings()).toEqual({ navTheme: 'light' });
  });

  it('resetSettings 清除存储并回到默认', () => {
    writeSettings({ navTheme: 'realDark' });
    expect(resetSettings()).toEqual({ navTheme: 'light' });
    expect(localStorage.getItem('my-admin.settings')).toBeNull();
  });
});

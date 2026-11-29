import { MoonOutlined, TranslationOutlined } from '@ant-design/icons';
import {
  getAllLocales,
  getLocale,
  setLocale,
  useIntl,
  useModel,
} from '@umijs/max';
import { Button, Dropdown, Flex } from 'antd';
import { useState } from 'react';
import {
  type AppSettings,
  readSettings,
  writeSettings,
} from '@/theme/settings';

// 语言名用各自语言书写，切换前后都可辨认。
const LOCALE_NAMES: Record<string, string> = {
  'zh-CN': '简体中文',
  'en-US': 'English',
};

/**
 * 导航区偏好入口：暗色开关 + 语言切换。桌面侧栏底部与移动导航抽屉共用一处，
 * 不悬浮遮挡内容，两者都是可聚焦按钮；语言菜单打开后焦点进入菜单，方向键选择。暗色写入 localStorage 并回写
 * initialState（ThemeProvider 经订阅同步 algorithm，ProLayout 同步 navTheme）；
 * 语言经 umi setLocale 切换并整页刷新，布局文案随之重新求值。
 */
export default function PreferencesControls({
  collapsed,
}: {
  collapsed: boolean;
}) {
  const { initialState, setInitialState } = useModel('@@initialState');
  const intl = useIntl();
  const darkLabel = intl.formatMessage({
    id: 'app.darkMode',
    defaultMessage: '暗色模式',
  });
  const languageLabel = intl.formatMessage({
    id: 'app.language',
    defaultMessage: '语言',
  });
  const dark =
    (initialState?.settings ?? readSettings()).navTheme === 'realDark';
  const locale = getLocale();
  const locales = getAllLocales();
  const [languageOpen, setLanguageOpen] = useState(false);

  const toggleDark = () => {
    const settings: AppSettings = { navTheme: dark ? 'light' : 'realDark' };
    writeSettings(settings);
    setInitialState((previous) => ({ ...previous, settings }));
  };

  return (
    <Flex
      vertical={collapsed}
      align="center"
      justify={collapsed ? 'center' : 'space-between'}
      gap="small"
    >
      <Button
        type="text"
        icon={<MoonOutlined aria-hidden="true" />}
        aria-label={collapsed ? darkLabel : undefined}
        aria-pressed={dark}
        title={collapsed ? darkLabel : undefined}
        onClick={toggleDark}
      >
        {collapsed ? null : darkLabel}
      </Button>
      {locales.length > 1 && (
        <Dropdown
          trigger={['click']}
          open={languageOpen}
          onOpenChange={setLanguageOpen}
          autoFocus
          menu={{
            items: locales.map((key) => ({
              key,
              label: LOCALE_NAMES[key] ?? key,
            })),
            selectable: true,
            selectedKeys: [locale],
            onClick: ({ key }) => {
              if (key !== locale) setLocale(key);
            },
          }}
        >
          <Button
            type="text"
            icon={<TranslationOutlined aria-hidden="true" />}
            aria-label={collapsed ? languageLabel : undefined}
            aria-haspopup="menu"
            aria-expanded={languageOpen}
            title={collapsed ? languageLabel : undefined}
          >
            {collapsed ? null : (LOCALE_NAMES[locale] ?? locale)}
          </Button>
        </Dropdown>
      )}
    </Flex>
  );
}

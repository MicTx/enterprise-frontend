// 用户偏好只有主题；布局参数的真源是 config/defaultSettings.ts，不随用户存储漂移。
// 旧版本整份 ProLayout 设置写在同一键下：读取时只认 navTheme，其余键忽略。
export interface AppSettings {
  navTheme: 'light' | 'realDark';
}

const DEFAULT_SETTINGS: AppSettings = { navTheme: 'light' };

const STORAGE_KEY = 'my-admin.settings';

export function readSettings(): AppSettings {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    const stored = raw
      ? (JSON.parse(raw) as Partial<AppSettings> | null)
      : null;
    return stored?.navTheme === 'realDark'
      ? { navTheme: 'realDark' }
      : { ...DEFAULT_SETTINGS };
  } catch {
    // 损坏数据回落默认值，不阻塞应用启动
    return { ...DEFAULT_SETTINGS };
  }
}

export function writeSettings({ navTheme }: AppSettings): void {
  localStorage.setItem(STORAGE_KEY, JSON.stringify({ navTheme }));
  emitChange();
}

export function resetSettings(): AppSettings {
  localStorage.removeItem(STORAGE_KEY);
  emitChange();
  return { ...DEFAULT_SETTINGS };
}

// 变更订阅：rootContainer 层组件（ThemeProvider）不能用 useModel——它们渲染在
// model Provider 之外（umi 运行时 rootContainer 是最外层包裹）。设置变更经此
// 轻量订阅通知外层主题同步切换，模型层（initialState）由消费方自行更新。
type Listener = (settings: AppSettings) => void;
const listeners = new Set<Listener>();

function emitChange() {
  const snapshot = readSettings();
  for (const listener of listeners) listener(snapshot);
}

export function subscribeSettings(listener: Listener): () => void {
  listeners.add(listener);
  return () => {
    listeners.delete(listener);
  };
}

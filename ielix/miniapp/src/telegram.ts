type InvoiceStatus = "paid" | "cancelled" | "failed" | "pending";

export interface TgWebApp {
  initData: string;
  initDataUnsafe: { user?: { id: number; first_name?: string; photo_url?: string } };
  colorScheme: "light" | "dark";
  version: string;
  ready(): void;
  expand(): void;
  close(): void;
  setHeaderColor?(color: string): void;
  setBackgroundColor?(color: string): void;
  disableVerticalSwipes?(): void;
  onEvent(event: string, cb: () => void): void;
  offEvent(event: string, cb: () => void): void;
  openInvoice(url: string, cb?: (status: InvoiceStatus) => void): void;
  openTelegramLink(url: string): void;
  BackButton: { show(): void; hide(): void; onClick(cb: () => void): void; offClick(cb: () => void): void };
  HapticFeedback?: {
    impactOccurred(style: "light" | "medium" | "heavy" | "rigid" | "soft"): void;
    notificationOccurred(type: "error" | "success" | "warning"): void;
    selectionChanged(): void;
  };
}

declare global {
  interface Window {
    Telegram?: { WebApp?: TgWebApp };
  }
}

export const tg: TgWebApp | undefined = window.Telegram?.WebApp;

/** Raw signed initData string. Empty when the app is opened outside Telegram. */
export const initData: string = tg?.initData ?? "";

export function setupTelegram(): void {
  if (!tg) return;
  tg.ready();
  tg.expand();
  tg.disableVerticalSwipes?.();
  applyTheme();
  tg.onEvent("themeChanged", applyTheme);
}

function applyTheme(): void {
  const scheme = tg?.colorScheme ?? "dark";
  document.documentElement.dataset.theme = scheme;
  const bg = scheme === "dark" ? "#0a0b1e" : "#f4f5fb";
  tg?.setHeaderColor?.(bg);
  tg?.setBackgroundColor?.(bg);
}

export const haptic = {
  tap: () => tg?.HapticFeedback?.impactOccurred("light"),
  select: () => tg?.HapticFeedback?.selectionChanged(),
  success: () => tg?.HapticFeedback?.notificationOccurred("success"),
  error: () => tg?.HapticFeedback?.notificationOccurred("error"),
};

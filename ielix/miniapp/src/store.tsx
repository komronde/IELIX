import { createContext, useCallback, useContext, useEffect, useMemo, useRef, useState, type ReactNode } from "react";
import { api, ApiError } from "./api";
import { haptic, tg } from "./telegram";
import type { Access, MeResponse } from "./types";

export type Route =
  | { name: "home" }
  | { name: "practice" }
  | { name: "progress" }
  | { name: "profile" }
  | { name: "plans" }
  | { name: "writing" }
  | { name: "speaking" }
  | { name: "reading" }
  | { name: "listening" }
  | { name: "attempt"; id: number };

export const TAB_ROUTES = ["home", "practice", "progress", "profile"] as const;

interface Paywall {
  code: string;
  message: string;
}

interface Store {
  me: MeResponse | null;
  loading: boolean;
  bootError: string | null;
  refresh: () => Promise<MeResponse | null>;
  setMe: (me: MeResponse) => void;
  setAccess: (access: Access) => void;
  route: Route;
  push: (route: Route) => void;
  back: () => void;
  tab: (name: (typeof TAB_ROUTES)[number]) => void;
  canGoBack: boolean;
  toast: (message: string, kind?: "info" | "error" | "success") => void;
  toastState: { id: number; message: string; kind: string } | null;
  paywall: Paywall | null;
  closePaywall: () => void;
  /** Central error handler: opens the paywall on 402, otherwise shows a toast. */
  handleError: (err: unknown) => void;
}

const Ctx = createContext<Store | null>(null);

export function useStore(): Store {
  const value = useContext(Ctx);
  if (!value) throw new Error("StoreProvider missing");
  return value;
}

export function StoreProvider({ children }: { children: ReactNode }) {
  const [me, setMeState] = useState<MeResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [bootError, setBootError] = useState<string | null>(null);
  const [stack, setStack] = useState<Route[]>([{ name: "home" }]);
  const [toastState, setToastState] = useState<Store["toastState"]>(null);
  const [paywall, setPaywall] = useState<Paywall | null>(null);
  const toastTimer = useRef<number>();

  const refresh = useCallback(async () => {
    try {
      const data = await api.get<MeResponse>("/api/me");
      setMeState(data);
      setBootError(null);
      return data;
    } catch (e) {
      setBootError(e instanceof Error ? e.message : "Could not load your account.");
      return null;
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void refresh();
  }, [refresh]);

  const toast = useCallback((message: string, kind: "info" | "error" | "success" = "info") => {
    window.clearTimeout(toastTimer.current);
    setToastState({ id: Date.now(), message, kind });
    toastTimer.current = window.setTimeout(() => setToastState(null), 3800);
  }, []);

  const push = useCallback((route: Route) => setStack((s) => [...s, route]), []);
  const back = useCallback(() => setStack((s) => (s.length > 1 ? s.slice(0, -1) : s)), []);
  const tab = useCallback((name: (typeof TAB_ROUTES)[number]) => setStack([{ name }]), []);

  const setMe = useCallback((value: MeResponse) => setMeState(value), []);
  const setAccess = useCallback((access: Access) => setMeState((m) => (m ? { ...m, access } : m)), []);

  const handleError = useCallback(
    (err: unknown) => {
      if (err instanceof ApiError && err.isPaywall) {
        haptic.error();
        setPaywall({ code: err.code, message: err.message });
        void refresh();
        return;
      }
      haptic.error();
      toast(err instanceof Error ? err.message : "Something went wrong.", "error");
    },
    [refresh, toast],
  );

  const route = stack[stack.length - 1];
  const canGoBack = stack.length > 1;

  // Native Telegram back button mirrors in-app navigation.
  useEffect(() => {
    if (!tg) return;
    if (canGoBack) tg.BackButton.show();
    else tg.BackButton.hide();
    tg.BackButton.onClick(back);
    return () => tg?.BackButton.offClick(back);
  }, [canGoBack, back]);

  const value = useMemo<Store>(
    () => ({
      me,
      loading,
      bootError,
      refresh,
      setMe,
      setAccess,
      route,
      push,
      back,
      tab,
      canGoBack,
      toast,
      toastState,
      paywall,
      closePaywall: () => setPaywall(null),
      handleError,
    }),
    [me, loading, bootError, refresh, setMe, setAccess, route, push, back, tab, canGoBack, toast, toastState, paywall, handleError],
  );

  return <Ctx.Provider value={value}>{children}</Ctx.Provider>;
}

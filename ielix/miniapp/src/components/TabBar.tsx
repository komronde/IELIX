import { TAB_ROUTES, useStore } from "../store";
import { haptic } from "../telegram";
import { Icon } from "./Icon";

const TABS: { name: (typeof TAB_ROUTES)[number]; label: string; icon: string }[] = [
  { name: "home", label: "Home", icon: "home" },
  { name: "practice", label: "Practice", icon: "grid" },
  { name: "progress", label: "Progress", icon: "chart" },
  { name: "profile", label: "Profile", icon: "user" },
];

export function TabBar() {
  const { route, tab } = useStore();
  return (
    <nav className="tabbar" aria-label="Main">
      {TABS.map((t) => (
        <button
          key={t.name}
          className={route.name === t.name ? "active" : ""}
          onClick={() => { haptic.select(); tab(t.name); }}
          aria-current={route.name === t.name ? "page" : undefined}
        >
          <Icon name={t.icon} size={22} />
          <span>{t.label}</span>
        </button>
      ))}
    </nav>
  );
}

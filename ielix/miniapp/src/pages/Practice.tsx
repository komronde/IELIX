import { Icon } from "../components/Icon";
import { ModuleBadge, PageHeader, Spinner, UsageBar } from "../components/ui";
import { MODULE_META, MODULES } from "../format";
import { useStore } from "../store";
import { haptic } from "../telegram";

export function PracticePage() {
  const { me, push } = useStore();
  if (!me) return <Spinner />;
  const { access } = me;
  return (
    <div className="stack fade-in">
      <PageHeader title="Practice" subtitle="Pick a skill and start training" />
      {!access.active ? (
        <button className="card notice action" onClick={() => push({ name: "plans" })}>
          <Icon name="lock" size={18} />
          <span>{access.trial_available ? "Start your free trial to unlock practice" : "Choose a plan to unlock practice"}</span>
          <Icon name="chevron" size={16} />
        </button>
      ) : null}
      {MODULES.map((m) => (
        <button key={m} className={`card practice-card tone-${MODULE_META[m].tone}`} onClick={() => { haptic.tap(); push({ name: m }); }}>
          <ModuleBadge module={m} size={52} />
          <div className="grow">
            <h3>{MODULE_META[m].label}</h3>
            <p className="muted small">{MODULE_META[m].blurb}</p>
            {access.active ? <UsageBar used={access.used[m]} limit={access.limits[m]} /> : null}
          </div>
          <Icon name="chevron" />
        </button>
      ))}
    </div>
  );
}

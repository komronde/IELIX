import { Icon } from "./components/Icon";
import { Paywall } from "./components/Paywall";
import { TabBar } from "./components/TabBar";
import { Spinner, Toast } from "./components/ui";
import { AttemptView } from "./pages/AttemptView";
import { HomePage } from "./pages/Home";
import { PlansPage } from "./pages/Plans";
import { PracticePage } from "./pages/Practice";
import { Onboarding, ProfilePage } from "./pages/Profile";
import { ProgressPage } from "./pages/Progress";
import { QuizPage } from "./pages/Quiz";
import { SpeakingPage } from "./pages/Speaking";
import { WritingPage } from "./pages/Writing";
import { StoreProvider, TAB_ROUTES, useStore } from "./store";
import { initData } from "./telegram";

function OpenInTelegram() {
  return (
    <div className="screen-center">
      <div className="brand big">IELIX</div>
      <div className="sheet-icon"><Icon name="lock" size={28} /></div>
      <h2>Open IELIX in Telegram</h2>
      <p className="muted">This Mini App signs you in securely through Telegram. Please launch it from our bot.</p>
    </div>
  );
}

function Shell() {
  const { me, loading, bootError, route, refresh } = useStore();

  if (loading) return <div className="screen-center"><Spinner label="Loading IELIX…" /></div>;
  if (!me) {
    return (
      <div className="screen-center">
        <h2>Couldn't load your account</h2>
        <p className="muted">{bootError}</p>
        <button className="btn btn-primary" onClick={() => void refresh()}>Try again</button>
      </div>
    );
  }
  if (!me.user.onboarded) {
    return (
      <main className="page">
        <Onboarding user={me.user} />
        <Toast />
      </main>
    );
  }

  const isTab = (TAB_ROUTES as readonly string[]).includes(route.name);
  let page;
  switch (route.name) {
    case "home": page = <HomePage />; break;
    case "practice": page = <PracticePage />; break;
    case "progress": page = <ProgressPage />; break;
    case "profile": page = <ProfilePage />; break;
    case "plans": page = <PlansPage />; break;
    case "writing": page = <WritingPage />; break;
    case "speaking": page = <SpeakingPage />; break;
    case "reading": page = <QuizPage module="reading" />; break;
    case "listening": page = <QuizPage module="listening" />; break;
    case "attempt": page = <AttemptView id={route.id} />; break;
  }

  return (
    <>
      <main className={`page ${isTab ? "with-tabs" : ""}`} key={route.name + ("id" in route ? route.id : "")}>{page}</main>
      {isTab ? <TabBar /> : null}
      <Paywall />
      <Toast />
    </>
  );
}

export default function App() {
  if (!initData) return <OpenInTelegram />;
  return (
    <StoreProvider>
      <Shell />
    </StoreProvider>
  );
}

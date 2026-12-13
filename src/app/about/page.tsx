import type { Metadata } from "next";
import Link from "next/link";
import { GAME_FACTS } from "@/components/home/home-data";
import { LEAD, READ, SiteIntro, SitePage, SiteSection, TEXT_LINK } from "@/components/home/SitePage";
import enHome from "@/i18n/messages/en/home.json";
import { DOCS_URL, REPO_URL, SITE_NAME } from "@/lib/site";

const DESCRIPTION = "About Spec Builds Racing, a non-commercial fork of LibreCorsa.";

export const metadata: Metadata = {
  title: "About",
  description: DESCRIPTION,
  alternates: { canonical: "/about" },
  openGraph: { type: "website", url: "/about", siteName: SITE_NAME, title: `About | ${SITE_NAME}`, description: DESCRIPTION, locale: "en_US" },
  twitter: { card: "summary", title: `About | ${SITE_NAME}`, description: DESCRIPTION },
};

export default function AboutPage() {
  return (
    <SitePage>
      <SiteIntro title={`About ${SITE_NAME}`}>
        <p className={LEAD}>
          {SITE_NAME} is a free, open-source racing simulator that runs in your browser. Drive hot laps, career seasons, time
          trials and races against AI, join multiplayer rooms and post lap times online, on a computer, phone or tablet, with
          nothing to install.
        </p>
      </SiteIntro>

      <SiteSection id="game" title="What is in it">
        <p className={READ}>
          Every{" "}
          <Link href="/cars" className={TEXT_LINK}>
            car
          </Link>{" "}
          and{" "}
          <Link href="/circuits" className={TEXT_LINK}>
            circuit
          </Link>{" "}
          has its own list, with who made it.
        </p>
        <dl className="m-0 flex max-w-[68ch] flex-col">
          {GAME_FACTS.map((fact) => {
            const { label, text } = enHome.hub.facts[fact];
            return (
              <div key={fact} className="grid grid-cols-[110px_minmax(0,1fr)] gap-x-5 border-t border-lc-line py-3.5 max-sm:grid-cols-1 max-sm:gap-y-1">
                <dt className="lc-lbl pt-0.5">{label}</dt>
                <dd className="lc-body m-0 text-[16px] text-lc-chalk">{text}</dd>
              </div>
            );
          })}
        </dl>
      </SiteSection>

      <SiteSection id="accounts" title="Accounts and sign-in">
        <p className={READ}>
          You don’t need an account to play. An account is optional: signing in with Google, Discord, Steam or a passkey
          keeps your driver names and save the same on every device you play on.
        </p>
        <p className={READ}>
          Signing in with Google asks only for Google’s basic sign-in. {SITE_NAME} keeps the id Google gives your account
          and uses it only to sign you in. It never receives or stores your email, name or photo, and nothing about your
          account is shared, sold or used for advertising.{" "}
          <Link href="/privacy" className={TEXT_LINK}>
            The privacy policy
          </Link>{" "}
          says what an account stores and how to delete it.
        </p>
      </SiteSection>

      <SiteSection id="maker" title="Who makes it">
        <p className={READ}>
          {SITE_NAME} is an independent, strictly non-commercial fork of{" "}
          <a href="https://librecorsa.org" className={TEXT_LINK}>LibreCorsa</a> by Alp Yalay and contributors. Our code is on{" "}
          <a href={REPO_URL} className={TEXT_LINK}>
            GitHub
          </a>
          , and the{" "}
          <a href={DOCS_URL} className={TEXT_LINK}>
            docs
          </a>{" "}
          explain how it works. Contact the{" "}
          <a href={REPO_URL + "/issues"} className={TEXT_LINK}>Spec Builds Racing maintainers</a> with questions about this fork.
        </p>
        <p className={READ}>
          <Link href="/stats" className={TEXT_LINK}>
            Public stats
          </Link>
          {" · "}
          <Link href="/press" className={TEXT_LINK}>
            Press &amp; media
          </Link>
          {" · "}
          <Link href="/privacy" className={TEXT_LINK}>
            Privacy policy
          </Link>
        </p>
      </SiteSection>
    </SitePage>
  );
}

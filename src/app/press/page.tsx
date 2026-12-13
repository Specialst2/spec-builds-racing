import type { Metadata } from "next";
import { LEAD, READ, SiteIntro, SitePage, SiteSection, TEXT_LINK } from "@/components/home/SitePage";
import { Button } from "@/components/ui";
import { Icon } from "@/components/ui/icons";
import { withBasePath } from "@/lib/base-path";
import { coverage, discussions, PRESS_KIT_ZIP } from "@/lib/press";
import { CoverageList } from "./CoverageList";
import { CARD_ICON, CARD_LINK, day } from "./press-ui";

export const metadata: Metadata = { title: "Press & media" };

export default function PressPage() {
  const articles = coverage();
  const threads = discussions();
  return (
    <SitePage wide className="motion-safe:scroll-smooth">
      <SiteIntro title="Spec Builds Racing">
        <p className={LEAD}>
          Spec Builds Racing is an independent, non-commercial fork of{" "}
          <a className={TEXT_LINK} href="https://librecorsa.org">LibreCorsa</a> by Alp Yalay and contributors.
          The articles and discussions below cover the original simulator.
        </p>
        <Button href={withBasePath(PRESS_KIT_ZIP)} download variant="secondary" icon={<Icon name="download" />}>
          Spec Builds Racing press kit (ZIP)
        </Button>
      </SiteIntro>

      <SiteSection id="coverage" title="Coverage">
        {articles.length ? (
          <CoverageList items={articles} />
        ) : (
          <p className={READ}>No articles listed.</p>
        )}
      </SiteSection>

      {threads.length ? (
        <SiteSection id="discussion" title="Mentions">
          <ul className="m-0 grid list-none grid-cols-1 gap-3 p-0 md:grid-cols-2">
            {threads.map((t) => (
              <li key={t.url} className="flex">
                <a href={t.url} target="_blank" rel="noopener" className={`${CARD_LINK} flex w-full items-start justify-between gap-4 px-4.5 py-4 sm:px-5`}>
                  <div className="flex min-w-0 flex-col gap-1">
                    <h3 className="m-0 text-[15px] leading-snug font-medium text-pretty text-lc-chalk">{t.title}</h3>
                    <p className="lc-body m-0 text-[14px] text-lc-slate">
                      {t.where} <span aria-hidden>·</span> <span className="lc-mono whitespace-nowrap">{day(t.date)}</span>
                      {t.engagement ? (
                        <>
                          {" "}
                          <span aria-hidden>·</span> {t.engagement}
                        </>
                      ) : null}
                    </p>
                  </div>
                  <Icon name="externalLink" className={`mt-0.5 ${CARD_ICON}`} />
                  <span className="sr-only">(opens in a new tab)</span>
                </a>
              </li>
            ))}
          </ul>
        </SiteSection>
      ) : null}

    </SitePage>
  );
}

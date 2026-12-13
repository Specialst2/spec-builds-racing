import type { Metadata } from "next";
import { HomeDownloads } from "@/components/home/HomeDownloads";
import { withBasePath } from "@/lib/base-path";
import { LEAD, SiteIntro, SitePage, TEXT_LINK } from "@/components/home/SitePage";
import { SITE_NAME } from "@/lib/site";

const DESCRIPTION =
  "Upstream LibreCorsa releases for Windows, macOS, Linux and Android. Spec Builds Racing is available in the browser.";

const SHARE_IMAGE = {
  url: "/opengraph-image.jpg",
  width: 1200,
  height: 630,
  alt: "Kuwait Motor Town in Spec Builds Racing",
};

export const metadata: Metadata = {
  title: "Download",
  description: DESCRIPTION,
  alternates: { canonical: "/download" },
  openGraph: {
    type: "website",
    url: "/download",
    siteName: SITE_NAME,
    title: `Download | ${SITE_NAME}`,
    description: DESCRIPTION,
    locale: "en_US",
    images: [SHARE_IMAGE],
  },
  twitter: {
    card: "summary_large_image",
    title: `Download | ${SITE_NAME}`,
    description: DESCRIPTION,
    images: [SHARE_IMAGE],
  },
};

export default function DownloadPage() {
  return (
    <SitePage>
      <SiteIntro title="Upstream LibreCorsa downloads">
        <p className={LEAD}>
          These releases belong to <a href="https://librecorsa.org" className={TEXT_LINK}>LibreCorsa</a>, the original simulator by Alp Yalay.
          You can <a href={withBasePath("/play")} className={TEXT_LINK}>play Spec Builds Racing in your browser</a>.
        </p>
      </SiteIntro>

      <HomeDownloads variant="page" />
    </SitePage>
  );
}

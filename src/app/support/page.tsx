import { SiteIntro, SitePage, TEXT_LINK } from "@/components/home/SitePage";
import { REPO_URL } from "@/lib/site";

export default function SupportPage() {
  return (
    <SitePage>
      <SiteIntro title="Spec Builds Racing">
        <p>Spec Builds Racing is strictly non-commercial. You can report problems and contribute to the{" "}
          <a href={REPO_URL} className={TEXT_LINK}>source repository</a>.
        </p>
      </SiteIntro>
    </SitePage>
  );
}

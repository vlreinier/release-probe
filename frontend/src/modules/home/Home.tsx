// The blank-shell landing. Product names and commands are intentionally not translated;
// every stable sentence goes through Trans and is checked against frontend/i18n.json.
import { Code, Page, Text, Trans } from "@terpjs/react-core";

const APP_TITLE = "Release Probe";

export function Home() {
  return (
    <Page title={APP_TITLE}>
      <Text measure="base">
        <Trans
          id="home.blank.running"
          message="Je app draait: inloggen, beheer en audit zijn al aangesloten."
        />
      </Text>
      <Text measure="base">
        <Trans id="home.blank.add.before" message="Voeg je eerste module toe met" />{" "}
        <Code>uv run terp new module &lt;name&gt;</Code>{" "}
        <Trans
          id="home.blank.add.after"
          message="en deze verschijnt automatisch in de navigatie."
        />
      </Text>
    </Page>
  );
}

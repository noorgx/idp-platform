import { createFrontendModule } from '@backstage/frontend-plugin-api';
import { HomePageWidgetBlueprint } from '@backstage/plugin-home-react/alpha';
import { MarkdownContent } from '@backstage/core-components';

const content = `
## Internal Developer Platform

- **[Catalog](/):** every service, its owner, system and lifecycle
- **[Create](/create):** golden-path template for a web app, API or worker
- **Deploys:** commit to the GitOps repo, ArgoCD syncs it (15 s commit to running on kind)
- **Dashboards:** Grafana *Platform services*, shipped as code
`;

const gettingStartedWidget = HomePageWidgetBlueprint.make({
  name: 'getting-started',
  params: {
    name: 'GettingStarted',
    title: 'Getting Started',
    description: 'Tips and links to help you get started with Backstage',
    components: async () => ({
      Content: () => <MarkdownContent content={content} />,
    }),
  },
});

export const homeModule = createFrontendModule({
  pluginId: 'home',
  extensions: [gettingStartedWidget],
});

# What each platform asks before a tool may post for us (read 22 December 2026)

Read from each platform's own documentation, through a search of those sites. Nothing here was tested with a real account. It is not legal advice.

| Platform | Posting to our own account through the API | Source |
|---|---|---|
| Bluesky | An app password; no app review step in the flow the tool uses | the tool's source; not checked against a policy page |
| Facebook page, Instagram | Standard access is enough for accounts we own or manage; App Review is for apps that serve other people's accounts | [access levels](https://developers.facebook.com/docs/graph-api/overview/access-levels), [Instagram overview](https://developers.facebook.com/documentation/instagram-platform/overview) |
| Threads | Not checked | |
| X | Paid by use: $0.015 for a post, $0.20 for a post that contains a link | [pricing](https://docs.x.com/x-api/getting-started/pricing) |
| YouTube | Since 2 November 2026, uploads from unverified projects are no longer locked to private; 100 uploads a day by default | [revision history](https://developers.google.com/youtube/v3/revision_history) |
| LinkedIn, personal profile | `w_member_social` permission; how an app gets it was not confirmed | [community management](https://learn.microsoft.com/en-us/linkedin/marketing/community-management/community-management-overview) |
| LinkedIn, company page | An access application by a registered organization with a verified business e-mail; a development tier first (500 calls a day), then a review with a screen recording | [app review](https://learn.microsoft.com/en-us/linkedin/marketing/community-management-app-review) |
| TikTok | Private posts only until the app passes an audit, and the guidelines do not accept tools for internal use | [direct post](https://developers.tiktok.com/docs/en/content-posting-api-reference-direct-post), [guidelines](https://developers.tiktok.com/docs/en/content-sharing-guidelines) |

What follows for a release pipeline: TikTok stays manual, and the LinkedIn company page waits for its application.

# Static export troubleshooting

| Symptom | Check |
| --- | --- |
| Routes request headers at build time or cannot find a locale | Check the selected request config, root-param availability, missing legacy `setRequestLocale` in the relevant independently rendered entry point, or another request-time API. Give metadata its validated locale explicitly. |
| Built homepage works but direct locale routes or translated slugs 404 | Compare the production host's route resolution with `out/`. Check slash policy and `basePath`. Proxy, Next.js runtime rewrites, and the next-intl `pathnames` mapping cannot generate missing export files. |
| Root only works in `next dev` | Verify root on the exported output. Prefer an existing host redirect or a real exported selector. If using a framework root redirect that produces static HTML, inspect the artifact and served response before making claims about the redirect or its HTTP status. |
| Dynamic route missing in a specific locale | Review parent static params and child params generation. Check the locale's actual source entry and its final slug. |
| Message loads the wrong locale or the build cannot resolve the import | Verify the provider and request configuration used by the build. Confirm locale validation, case-sensitive paths and matching exports from the actual message inventory. |
| Types allow invalid message names | Confirm the v4 `AppConfig` augmentation is included in project typechecking, plus typed ICU arguments if configured. Run the existing key and argument checks across messages. |

Check positive locale paths and a representative absent locale. Serve actual artifacts when using an export, preserving the host’s routing semantics. Distinguish partial fixture results from a completed production build.

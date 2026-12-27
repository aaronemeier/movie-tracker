#!/usr/bin/env node

/* eslint-disable @typescript-eslint/no-require-imports */
const {gitDescribeSync} = require('git-describe');

const path = require('path');
const fs = require('fs');

const file = path.resolve(__dirname, '..', 'src', 'config', 'version.ts');

const describe = () => {
  // APP_VERSION wins, e.g. when building a container image without git metadata
  if (process.env.APP_VERSION) {
    return {tag: process.env.APP_VERSION, raw: process.env.APP_VERSION};
  }
  try {
    const info = gitDescribeSync({
      longSemver: true,
      dirtySemver: false
    });
    return info.tag ? info : null;
  } catch {
    return null;
  }
};

const writeVersion = () => {
  const info = describe();
  if (!info) {
    console.log(`No git tag found, keeping ${path.relative(path.resolve(__dirname, '..'), file)} as is`);
    return;
  }

  fs.writeFileSync(file,
    `// IMPORTANT: THIS FILE IS AUTO GENERATED! DO NOT MANUALLY EDIT
export const VERSION = ${JSON.stringify(info, null, 4)};
`, {encoding: 'utf-8'});

  console.log(`Wrote version info ${info.raw} to ${path.relative(path.resolve(__dirname, '..'), file)}`);
}

writeVersion();

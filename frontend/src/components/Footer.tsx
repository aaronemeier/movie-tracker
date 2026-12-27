'use client';

import Link from 'next/link';

import {Constants} from '@/config';
import {VERSION} from '@/config/version';
import LocaleSwitcher from '@/components/LocaleSwitcher';

export default function Footer() {
  return (
    <footer className="text-muted pt-3">
      <div className="container">
        <hr />
        <div className="row text-center">
          <LocaleSwitcher />

          <p className="col text-end">
            <Link className="text-secondary" href={Constants.REPOSITORY_URL} target="_blank">
              {VERSION?.tag}
            </Link>
          </p>
        </div>
      </div>
    </footer>
  );
}

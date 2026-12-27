'use client';
import SearchButton from '@/components/media/SearchButton';
import {useRouter} from '@/i18n/navigation';
import {FormEvent, useState} from 'react';
import styles from './SearchButton.module.scss';
import clsx from 'clsx';

export default function SearchBar() {
  const [page] = useState(1);
  const router = useRouter();

  const onSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    const formData = new FormData(event.currentTarget);
    const query = formData.get('search') as string;
    router.push({pathname: '/search', query: {query, page}});
  };

  return (
    <div className="container align-content-center">
      <form onSubmit={onSubmit}>
        <div className="col-12">
          <div className="row p-5">
            <div className="col-10 p-0 m-0">
              <input
                data-testid="search"
                aria-label="Search"
                className={clsx([styles.search, 'form-control', 'rounded-0'])}
                id="search"
                placeholder="Search Movies or TV Shows..."
                type="search"
                name="search"
              />
            </div>
            <div className="col-1 p-0 m-0">
              <SearchButton />
            </div>
          </div>
        </div>
      </form>
    </div>
  );
}

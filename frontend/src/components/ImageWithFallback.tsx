import React, {useState} from 'react';
import Image from 'next/image';

interface ImageWithFallbackProps {
  src: string;
  alt: string;
  [key: string]: unknown;
}

export default function ImageWithFallback(props: ImageWithFallbackProps) {
  const {src, alt, ...rest} = props;
  const [imgSrc, setImgSrc] = useState(src);

  return <Image src={imgSrc} alt={alt} onError={() => setImgSrc('/cover.png')} {...rest} />;
}

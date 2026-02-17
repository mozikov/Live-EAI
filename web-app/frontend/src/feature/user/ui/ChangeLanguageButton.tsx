import { useEffect } from 'react';
import { useTranslation } from 'react-i18next';
import { useSearchParams } from 'react-router-dom';

import { css } from '@emotion/react';

import { TextButton } from '~/shared/ui';
import { LanguageEnum, QueryParamEnum } from '~/shared/config';

const buttonStyles = css`
  width: 32px !important;
`;

export const ChangeLanguageButton = () => {
  const { i18n } = useTranslation();
  const [searchParams, setSearchParams] = useSearchParams();

  const defaultLanguage = searchParams.get(QueryParamEnum.lang);
  const defaultIsVideoRule = searchParams.get(QueryParamEnum.isEmotion);

  const onChangeLanguageHandle = () => {
    const currentLanguage =
      i18n.language === LanguageEnum.RU ? LanguageEnum.EN : LanguageEnum.RU;

    i18n.changeLanguage(currentLanguage, () =>
      setSearchParams({ lang: currentLanguage }),
    );
  };

  useEffect(() => {
    const getDefaultLanguage = (): string => {
      if (
        defaultLanguage &&
        Object.values(LanguageEnum).includes(defaultLanguage as LanguageEnum)
      ) {
        return defaultLanguage;
      }

      return i18n.language;
    };

    const selectedLanguage = getDefaultLanguage();

    setTimeout(() => {
      i18n.changeLanguage(selectedLanguage, () =>
        setSearchParams(prevSearchParams => {
          const params = Object.fromEntries(prevSearchParams.entries());

          return {
            ...params,
            lang: selectedLanguage,
            [QueryParamEnum.isEmotion]:
              defaultIsVideoRule !== null ? defaultIsVideoRule : 'true',
          };
        }),
      );
    });
  }, [defaultLanguage]);

  return (
    <TextButton css={buttonStyles} onClick={onChangeLanguageHandle}>
      {i18n.language}
    </TextButton>
  );
};

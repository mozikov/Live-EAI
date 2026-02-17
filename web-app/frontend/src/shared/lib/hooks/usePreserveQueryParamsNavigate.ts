import { NavigateOptions, useLocation, useNavigate } from 'react-router-dom';

export const usePreserveQueryParamsNavigate = () => {
  const navigate = useNavigate();
  const { search } = useLocation();

  return (path: string, options?: NavigateOptions) => {
    navigate(path + search, options);
  };
};

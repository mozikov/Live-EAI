export type ResponseListType<T> = {
  data: T;
};

export type ResponseErrorType = {
  data: {
    detail: string;
  };
};

export type ValuesType<T> = {
  initialData: T;
  actions: {
    [key: string]: (state: T, payload?: any) => Partial<T>;
  };
};

export type ValidateErrorEntityType<Values = any> = {
  values: Values;
  errorFields: {
    name: string[];
    errors: string[];
  }[];
  outOfDate: boolean;
};

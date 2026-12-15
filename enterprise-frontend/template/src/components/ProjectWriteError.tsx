import { type AxiosError, FormattedMessage } from '@umijs/max';
import { Alert } from 'antd';

export function isMissingProject(error: unknown) {
  const response = (error as AxiosError<{ errorCode?: string }> | null)
    ?.response;
  return (
    response?.status === 404 && response.data?.errorCode === 'PROJECT_NOT_FOUND'
  );
}

export default function ProjectWriteError({
  missing,
  action,
}: {
  missing: boolean;
  action: 'save' | 'delete';
}) {
  if (missing) {
    return (
      <Alert
        type="error"
        showIcon
        title={
          <FormattedMessage
            id="projects.detail.notFound"
            defaultMessage="项目已不存在"
          />
        }
        description={
          action === 'save' ? (
            <FormattedMessage
              id="projects.form.missing"
              defaultMessage="无法保存更改。关闭前请复制需要保留的内容。"
            />
          ) : undefined
        }
      />
    );
  }
  return (
    <Alert
      type="error"
      showIcon
      title={
        action === 'save' ? (
          <FormattedMessage
            id="projects.form.saveFailed"
            defaultMessage="暂时无法确认保存结果。输入已保留在当前表单中，请先核对项目列表。"
          />
        ) : (
          <FormattedMessage
            id="projects.removeConfirm.failed"
            defaultMessage="暂时无法确认是否已删除，请先核对项目列表。"
          />
        )
      }
      description={
        <a
          href={window.location.href}
          target="_blank"
          rel="noopener noreferrer"
        >
          <FormattedMessage
            id="projects.checkResults"
            defaultMessage="在新标签页核对项目"
          />
        </a>
      }
    />
  );
}

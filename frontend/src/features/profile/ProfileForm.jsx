import { FIELD_GROUPS } from './profileFields.js';

const formatNumber = new Intl.NumberFormat('vi-VN', { maximumFractionDigits: 2 });

function ProfileField({ field, value, onChange }) {
  if (field.options) {
    return (
      <div className="profile-field">
        <label htmlFor={field.name}>{field.label}</label>
        <select id={field.name} value={value} onChange={(event) => onChange(event.target.value)}>
          {Object.entries(field.options).map(([key, label]) => (
            <option value={key} key={key}>{label}</option>
          ))}
        </select>
      </div>
    );
  }

  return (
    <div className="profile-field">
      <div className="field-heading">
        <label htmlFor={field.name}>{field.label}</label>
        <output htmlFor={field.name}>{formatNumber.format(value)} {field.unit}</output>
      </div>
      <input
        id={field.name}
        type="range"
        min={field.min}
        max={field.max}
        step={field.step}
        value={value}
        onChange={(event) => onChange(event.target.valueAsNumber)}
      />
    </div>
  );
}

export default function ProfileForm({ profile, onChange, onSubmit, disabled, busy }) {
  function submit(event) {
    event.preventDefault();
    onSubmit();
  }

  return (
    <form className="panel profile" onSubmit={submit} aria-labelledby="profile-title">
      <h2 id="profile-title">Hồ sơ đầu vào</h2>
      <div className="profile-groups">
        {FIELD_GROUPS.map((group) => (
          <fieldset key={group.title} disabled={busy}>
            <legend>{group.title}</legend>
            {group.fields.map((field) => (
              <ProfileField
                key={field.name}
                field={field}
                value={profile[field.name]}
                onChange={(value) => onChange(field.name, value)}
              />
            ))}
          </fieldset>
        ))}
      </div>
      <div className="profile-actions">
        <button className="primary" type="submit" disabled={disabled}>
          {busy ? 'Đang phân tích…' : 'Chạy cả hai phân tích'}
        </button>
      </div>
    </form>
  );
}
